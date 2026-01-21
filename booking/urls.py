from django.urls import path
from .views import create_event, book_ticket, cancel_ticket

urlpatterns = [
    path("events/", create_event),
    path("events/<int:event_id>/book/", book_ticket),
    path("events/<int:event_id>/cancel/", cancel_ticket),
]
