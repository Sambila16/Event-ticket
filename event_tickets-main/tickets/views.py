from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from .models import Event, Ticket, Booking
from .forms import EventForm, TicketForm, BookingForm, UserRegistrationForm
import os

def home(request):
    events = Event.objects.all().order_by('-date')
    return render(request, 'tickets/home.html', {'events': events})

@login_required
def event_detail(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    tickets = event.tickets.all()
    return render(request, 'tickets/event_detail.html', {
        'event': event,
        'tickets': tickets
    })

@login_required
def book_ticket(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            quantity = form.cleaned_data['quantity']
            if quantity <= ticket.quantity_available:
                booking = form.save(commit=False)
                booking.user = request.user
                booking.ticket = ticket
                booking.total_price = ticket.price * quantity
                booking.save()
                
                # Update available tickets
                ticket.quantity_available -= quantity
                ticket.save()
                
                messages.success(request, 'Ticket booked successfully!')
                return redirect('booking_detail', booking_id=booking.id)
            else:
                messages.error(request, 'Not enough tickets available!')
    else:
        form = BookingForm()
    return render(request, 'tickets/book_ticket.html', {
        'form': form,
        'ticket': ticket
    })

@login_required
def booking_detail(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    return render(request, 'tickets/booking_detail.html', {'booking': booking})

@login_required
def download_ticket(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    if booking.ticket_file:
        return FileResponse(booking.ticket_file, as_attachment=True)
    messages.error(request, 'Ticket file not found!')
    return redirect('booking_detail', booking_id=booking.id)

# Admin views
@login_required
def create_event(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('home')
        
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            event = form.save()
            messages.success(request, 'Event created successfully!')
            return redirect('event_detail', event_id=event.id)
    else:
        form = EventForm()
    return render(request, 'tickets/create_event.html', {'form': form})

@login_required
def add_ticket(request, event_id):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('home')
        
    event = get_object_or_404(Event, id=event_id)
    if request.method == 'POST':
        form = TicketForm(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.event = event
            ticket.save()
            messages.success(request, 'Ticket added successfully!')
            return redirect('event_detail', event_id=event.id)
    else:
        form = TicketForm()
    return render(request, 'tickets/add_ticket.html', {
        'form': form,
        'event': event
    })

@login_required
def delete_event(request, event_id):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('home')
        
    event = get_object_or_404(Event, id=event_id)
    
    if request.method == 'POST':
        event_title = event.title
        event.delete()
        messages.success(request, f'Event "{event_title}" has been deleted successfully!')
        return redirect('home')
    
    return render(request, 'tickets/delete_event.html', {'event': event})

@login_required
def event_bookings(request, event_id):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('home')
        
    event = get_object_or_404(Event, id=event_id)
    # Get all bookings for this event through the tickets
    bookings = Booking.objects.filter(ticket__event=event).order_by('-booking_date')
    
    # Calculate summary statistics
    total_bookings = bookings.count()
    total_revenue = sum(booking.total_price for booking in bookings)
    total_tickets_sold = sum(booking.quantity for booking in bookings)
    
    # Group bookings by ticket type
    ticket_stats = {}
    for booking in bookings:
        ticket_type = booking.ticket.get_seat_type_display()
        if ticket_type not in ticket_stats:
            ticket_stats[ticket_type] = {
                'count': 0,
                'quantity': 0,
                'revenue': 0,
                'price': booking.ticket.price
            }
        ticket_stats[ticket_type]['count'] += 1
        ticket_stats[ticket_type]['quantity'] += booking.quantity
        ticket_stats[ticket_type]['revenue'] += booking.total_price
    
    context = {
        'event': event,
        'bookings': bookings,
        'total_bookings': total_bookings,
        'total_revenue': total_revenue,
        'total_tickets_sold': total_tickets_sold,
        'ticket_stats': ticket_stats,
    }
    
    return render(request, 'tickets/event_bookings.html', context)

def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Registration successful! Please login to continue.')
            return redirect('login')
    else:
        form = UserRegistrationForm()
    return render(request, 'tickets/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                next_url = request.GET.get('next', 'home')
                return redirect(next_url)
    else:
        form = AuthenticationForm()
    return render(request, 'tickets/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.success(request, 'You have been successfully logged out.')
    return redirect('home')

@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-booking_date')
    return render(request, 'tickets/my_bookings.html', {'bookings': bookings})

@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    
    if request.method == 'POST':
        # Restore ticket quantity
        ticket = booking.ticket
        ticket.quantity_available += booking.quantity
        ticket.save()
        
        # Delete the booking
        event_title = booking.ticket.event.title
        seat_type = booking.ticket.get_seat_type_display()
        quantity = booking.quantity
        
        booking.delete()
        
        messages.success(request, f'Your booking for "{event_title}" ({quantity} {seat_type} ticket(s)) has been cancelled successfully!')
        return redirect('my_bookings')
    
    return render(request, 'tickets/cancel_booking.html', {'booking': booking})
