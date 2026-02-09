from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.utils import timezone
from datetime import datetime, timedelta
import calendar

from .models import Doctor, Appointment, TimeSlot
from .forms import AppointmentForm, DateSelectionForm


def landing_page(request):
    """Main landing page with doctor profile and appointment booking."""
    doctors = Doctor.objects.filter(is_active=True)
    
    # Get the first active doctor for default display
    default_doctor = doctors.first()
    
    # Generate available dates (next 30 days)
    available_dates = []
    today = timezone.now().date()
    
    for i in range(30):
        date = today + timedelta(days=i)
        # Skip weekends
        if date.weekday() < 5:  # Monday = 0, Friday = 4
            available_dates.append(date)
    
    context = {
        'doctors': doctors,
        'default_doctor': default_doctor,
        'available_dates': available_dates,
        'form': AppointmentForm(),
    }
    return render(request, 'appointment/landing_page.html', context)


def available_dates(request):
    """HTMX endpoint to get available dates for a doctor."""
    doctor_id = request.GET.get('doctor')
    if not doctor_id:
        return HttpResponse('<p class="text-gray-500">Please select a doctor</p>')
    
    doctor = get_object_or_404(Doctor, id=doctor_id, is_active=True)
    
    # Generate calendar for next 30 days
    today = timezone.now().date()
    current_month = today.month
    current_year = today.year
    
    # Get available dates (dates with at least one available time slot)
    available_dates_list = []
    for i in range(30):
        date = today + timedelta(days=i)
        if date.weekday() < 5:  # Weekdays only
            has_slots = TimeSlot.objects.filter(
                doctor=doctor,
                date=date,
                is_available=True
            ).exists()
            if has_slots:
                available_dates_list.append(date)
    
    context = {
        'doctor': doctor,
        'available_dates': available_dates_list,
        'today': today,
    }
    return render(request, 'appointment/partials/calendar.html', context)


def available_times(request):
    """HTMX endpoint to get available time slots for a selected date."""
    doctor_id = request.GET.get('doctor')
    date_str = request.GET.get('date')
    
    if not doctor_id or not date_str:
        return HttpResponse('<p class="text-gray-500">Please select a date</p>')
    
    doctor = get_object_or_404(Doctor, id=doctor_id, is_active=True)
    
    try:
        selected_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        return HttpResponse('<p class="text-red-500">Invalid date format</p>')
    
    # Get available time slots
    time_slots = TimeSlot.objects.filter(
        doctor=doctor,
        date=selected_date,
        is_available=True
    ).order_by('start_time')
    
    context = {
        'doctor': doctor,
        'date': selected_date,
        'time_slots': time_slots,
    }
    return render(request, 'appointment/partials/time_slots.html', context)


@require_http_methods(["POST"])
def book_appointment(request):
    """Handle appointment booking form submission."""
    form = AppointmentForm(request.POST)
    
    if form.is_valid():
        appointment = form.save(commit=False)
        appointment.time_slot = form.cleaned_data['time_slot']
        appointment.save()
        
        # Return success message for HTMX
        if request.htmx:
            return render(request, 'appointment/partials/booking_success.html', {
                'appointment': appointment
            })
        
        messages.success(request, 'Your appointment has been booked successfully!')
        return redirect('landing_page')
    
    # Return form errors
    if request.htmx:
        return render(request, 'appointment/partials/booking_form.html', {
            'form': form
        })
    
    return redirect('landing_page')


def doctor_profile_partial(request, doctor_id):
    """HTMX endpoint to get doctor profile details."""
    doctor = get_object_or_404(Doctor, id=doctor_id, is_active=True)
    return render(request, 'appointment/partials/doctor_profile.html', {
        'doctor': doctor
    })


# Utility function to generate time slots
def generate_time_slots(request):
    """Generate time slots for doctors (admin utility)."""
    # This is a utility view - in production, this should be protected
    doctors = Doctor.objects.filter(is_active=True)
    today = timezone.now().date()
    
    slots_created = 0
    
    for doctor in doctors:
        # Generate slots for next 14 days
        for day_offset in range(14):
            date = today + timedelta(days=day_offset)
            
            # Skip weekends
            if date.weekday() >= 5:
                continue
            
            # Generate slots from 9 AM to 5 PM
            start_hour = 9
            end_hour = 17
            
            for hour in range(start_hour, end_hour):
                for minute in [0, 30]:
                    start_time = datetime.strptime(f"{hour:02d}:{minute:02d}", "%H:%M").time()
                    end_time = (datetime.combine(date, start_time) + timedelta(minutes=30)).time()
                    
                    # Check if slot already exists
                    if not TimeSlot.objects.filter(
                        doctor=doctor,
                        date=date,
                        start_time=start_time
                    ).exists():
                        TimeSlot.objects.create(
                            doctor=doctor,
                            date=date,
                            start_time=start_time,
                            end_time=end_time,
                            is_available=True
                        )
                        slots_created += 1
    
    return JsonResponse({
        'message': f'Successfully created {slots_created} time slots',
        'slots_created': slots_created
    })
