import json

from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from .models import Event, Booking


@csrf_exempt
@api_view(["POST"])
def create_event(request):
    """
    Create a new event with total tickets.
    Public endpoint.
    """
    data = request.data

    if "name" not in data or "tickets" not in data:
        return JsonResponse(
            {"error": "name and tickets are required"},
            status=400,
        )

    event = Event.objects.create(
        name=data["name"],
        total_tickets=data["tickets"],
        available_tickets=data["tickets"],
    )

    return JsonResponse(
        {
            "id": event.id,
            "name": event.name,
            "total_tickets": event.total_tickets,
            "available_tickets": event.available_tickets,
        },
        status=201,
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def book_ticket(request, event_id):
    """
    Book one ticket for the authenticated user.
    Max 2 tickets per user per event.
    """
    user_id = request.user.username

    with transaction.atomic():
        event = Event.objects.select_for_update().get(id=event_id)

        booking, _ = Booking.objects.get_or_create(
            user_id=user_id,
            event=event,
            defaults={"tickets": 0},
        )

        if booking.tickets >= 2:
            return JsonResponse(
                {"error": "User can book max 2 tickets per event"},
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

    return JsonResponse(
        {
            "status": "ticket booked",
            "event_id": event.id,
            "user": user_id,
            "tickets_booked": booking.tickets,
            "tickets_remaining": event.available_tickets,
        }
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def cancel_ticket(request, event_id):
    """
    Cancel one ticket for the authenticated user.
    """
    user_id = request.user.username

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

    return JsonResponse(
        {
            "status": "ticket cancelled",
            "event_id": event.id,
            "user": user_id,
            "tickets_remaining": event.available_tickets,
        }
    )

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_my_bookings(request):
    """
    Get all bookings for the authenticated user.
    """
    user_id = request.user.username

    bookings = (
        Booking.objects
        .select_related("event")
        .filter(user_id=user_id)
    )

    response = []
    for booking in bookings:
        response.append({
            "event_id": booking.event.id,
            "event_name": booking.event.name,
            "tickets_booked": booking.tickets,
            "total_tickets": booking.event.total_tickets,
            "available_tickets": booking.event.available_tickets,
        })

    return JsonResponse(
        {
            "user": user_id,
            "bookings": response,
        },
        status=200,
    )