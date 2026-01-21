from django.db import models


class Event(models.Model):
    name = models.CharField(max_length=100)
    total_tickets = models.PositiveIntegerField()
    available_tickets = models.PositiveIntegerField()

    def __str__(self) -> str:
        return f"{self.name} ({self.available_tickets}/{self.total_tickets})"


class Booking(models.Model):
    user_id = models.CharField(max_length=50)
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="bookings")
    tickets = models.PositiveIntegerField()

    class Meta:
        unique_together = ("user_id", "event")

    def __str__(self) -> str:
        return f"{self.user_id} -> {self.event.name} ({self.tickets})"
