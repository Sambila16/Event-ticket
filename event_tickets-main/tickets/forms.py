from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Event, Ticket, Booking

class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['title', 'description', 'date', 'venue', 'image']
        widgets = {
            'date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'description': forms.Textarea(attrs={'rows': 4}),
        }

class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['seat_type', 'price', 'quantity_available']
        widgets = {
            'price': forms.NumberInput(attrs={'step': '0.01'}),
        }

class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['quantity']
        widgets = {
            'quantity': forms.NumberInput(attrs={'min': 1}),
        } 