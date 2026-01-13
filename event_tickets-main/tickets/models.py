from django.db import models
from django.contrib.auth.models import User
class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    date = models.DateTimeField()
    venue = models.CharField(max_length=200)
    image = models.ImageField(upload_to='event_images/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

class Ticket(models.Model):
    SEAT_CHOICES = [
        ('PLATINUM', 'Platinum'),
        ('VIP_A', 'VIP A'),
        ('VIP_B', 'VIP B'),
        ('VIP_C', 'VIP C'),
        ('REGULAR', 'Regular'),
    ]

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='tickets')
    seat_type = models.CharField(max_length=10, choices=SEAT_CHOICES)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity_available = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.event.title} - {self.seat_type}"

class Booking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    booking_date = models.DateTimeField(auto_now_add=True)
    is_paid = models.BooleanField(default=False)
    ticket_file = models.FileField(upload_to='ticket_files/', null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.ticket.event.title}"
