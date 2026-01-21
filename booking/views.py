from django.shortcuts import render

# Create your views here.
import json
from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import Event, Booking


@csrf_exempt
def create_event(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    data = json.loads(request.body)

    event = Event.objects.create(
        name=data["name"],
        total_tickets=data["tickets"],
        available_tickets=data["tickets"],
    )

    return JsonResponse(
        {
            "id": event.id,
            "name": event.name,
            "available_tickets": event.available_tickets,
        },
        status=201,
    )


@csrf_exempt
def book_ticket(request, event_id):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    data = json.loads(request.body)
    user_id = data["user_id"]

    with transaction.atomic():
        # Row-level lock
        event = Event.objects.select_for_update().get(id=event_id)

        booking, _ = Booking.objects.get_or_create(
            user_id=user_id,
            event=event,
            defaults={"tickets": 0},
        )

        if booking.tickets >= 2:
            return JsonResponse(
                {"error": "User can book max 2 tickets for this event"},
                status=400,
            )

        if event.available_tickets <= 0:
            return JsonResponse(
                {"error": "No tickets available"},
                status=400,
            )

        booking.tickets += 1
        booking.save(update_fields=["tickets"])

        event.available_tickets -= 1
        event.save(update_fields=["available_tickets"])

    return JsonResponse({"status": "ticket booked"})


@csrf_exempt
def cancel_ticket(request, event_id):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    data = json.loads(request.body)
    user_id = data["user_id"]

    with transaction.atomic():
        event = Event.objects.select_for_update().get(id=event_id)
        booking = Booking.objects.get(user_id=user_id, event=event)

        booking.tickets -= 1
        if booking.tickets == 0:
            booking.delete()
        else:
            booking.save(update_fields=["tickets"])

        event.available_tickets += 1
        event.save(update_fields=["available_tickets"])

    return JsonResponse({"status": "ticket cancelled"})
