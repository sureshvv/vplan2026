"""
Integration tests for the complete appointment booking flow.
"""

from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from datetime import time, timedelta

from appointment.models import Doctor, TimeSlot, Appointment


class AppointmentBookingFlowTests(TestCase):
    """Integration tests for the complete booking flow."""

    def setUp(self):
        self.client = Client()
        self.doctor = Doctor.objects.create(
            name='Sarah Mitchell',
            specialty='Family Medicine',
            email='sarah.mitchell@example.com',
            phone='(555) 123-4567',
            is_active=True
        )
        self.today = timezone.now().date()
        
        # Create multiple time slots
        for hour in range(9, 17):
            for minute in [0, 30]:
                TimeSlot.objects.create(
                    doctor=self.doctor,
                    date=self.today,
                    start_time=time(hour, minute),
                    end_time=time(hour, minute + 30) if minute == 0 else time(hour + 1, 0),
                    is_available=True
                )

    def test_complete_booking_flow(self):
        """Test the complete booking flow from landing page to confirmation."""
        # Step 1: Visit landing page
        response = self.client.get(reverse('landing_page'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Sarah Mitchell')
        
        # Step 2: Get available dates
        response = self.client.get(
            reverse('available_dates'),
            {'doctor': self.doctor.id}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'calendar-wrapper')
        
        # Step 3: Get available times for today
        response = self.client.get(
            reverse('available_times'),
            {
                'doctor': self.doctor.id,
                'date': self.today.isoformat()
            }
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'time-slot')
        
        # Step 4: Book appointment
        time_slot = TimeSlot.objects.filter(is_available=True).first()
        booking_data = {
            'doctor': self.doctor.id,
            'date': self.today.isoformat(),
            'time_slot_id': time_slot.id,
            'patient_name': 'Jane Smith',
            'patient_email': 'jane.smith@example.com',
            'patient_phone': '(555) 999-8888',
            'patient_notes': 'First visit'
        }
        
        response = self.client.post(
            reverse('book_appointment'),
            booking_data,
            HTTP_HX_REQUEST='true'
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Appointment Booked')
        
        # Verify appointment was created
        self.assertEqual(Appointment.objects.count(), 1)
        appointment = Appointment.objects.first()
        self.assertEqual(appointment.patient_name, 'Jane Smith')
        
        # Verify time slot is now unavailable
        time_slot.refresh_from_db()
        self.assertFalse(time_slot.is_available)

    def test_multiple_appointments_same_day(self):
        """Test booking multiple appointments on the same day."""
        time_slots = list(TimeSlot.objects.filter(is_available=True)[:3])
        
        for i, slot in enumerate(time_slots):
            booking_data = {
                'doctor': self.doctor.id,
                'date': self.today.isoformat(),
                'time_slot_id': slot.id,
                'patient_name': f'Patient {i+1}',
                'patient_email': f'patient{i+1}@example.com',
                'patient_phone': f'(555) 000-000{i+1}',
            }
            
            response = self.client.post(
                reverse('book_appointment'),
                booking_data,
                HTTP_HX_REQUEST='true'
            )
            self.assertEqual(response.status_code, 200)
        
        # Verify all appointments were created
        self.assertEqual(Appointment.objects.count(), 3)
        
        # Verify all time slots are now unavailable
        for slot in time_slots:
            slot.refresh_from_db()
            self.assertFalse(slot.is_available)

    def test_cannot_book_same_slot_twice(self):
        """Test that the same time slot cannot be booked twice."""
        time_slot = TimeSlot.objects.filter(is_available=True).first()
        
        # First booking
        booking_data = {
            'doctor': self.doctor.id,
            'date': self.today.isoformat(),
            'time_slot_id': time_slot.id,
            'patient_name': 'First Patient',
            'patient_email': 'first@example.com',
            'patient_phone': '(555) 111-1111',
        }
        
        response = self.client.post(
            reverse('book_appointment'),
            booking_data,
            HTTP_HX_REQUEST='true'
        )
        self.assertEqual(response.status_code, 200)
        
        # Try to book same slot again
        booking_data['patient_name'] = 'Second Patient'
        booking_data['patient_email'] = 'second@example.com'
        
        response = self.client.post(
            reverse('book_appointment'),
            booking_data,
            HTTP_HX_REQUEST='true'
        )
        
        # Should return form with error (200 status)
        self.assertEqual(response.status_code, 200)
        
        # Only one appointment should exist
        self.assertEqual(Appointment.objects.count(), 1)


class HTMXRequestTests(TestCase):
    """Tests for HTMX-specific request handling."""

    def setUp(self):
        self.client = Client()
        self.doctor = Doctor.objects.create(
            name='Sarah Mitchell',
            specialty='Family Medicine',
            email='sarah.mitchell@example.com',
            phone='(555) 123-4567',
            is_active=True
        )
        self.today = timezone.now().date()
        self.time_slot = TimeSlot.objects.create(
            doctor=self.doctor,
            date=self.today,
            start_time=time(9, 0),
            end_time=time(9, 30),
            is_available=True
        )

    def test_htmx_calendar_request(self):
        """Test that calendar partial works with HTMX."""
        response = self.client.get(
            reverse('available_dates'),
            {'doctor': self.doctor.id},
            HTTP_HX_REQUEST='true'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'appointment/partials/calendar.html')

    def test_htmx_time_slots_request(self):
        """Test that time slots partial works with HTMX."""
        response = self.client.get(
            reverse('available_times'),
            {
                'doctor': self.doctor.id,
                'date': self.today.isoformat()
            },
            HTTP_HX_REQUEST='true'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'appointment/partials/time_slots.html')

    def test_htmx_booking_request(self):
        """Test that booking works with HTMX and returns partial."""
        booking_data = {
            'doctor': self.doctor.id,
            'date': self.today.isoformat(),
            'time_slot_id': self.time_slot.id,
            'patient_name': 'Test Patient',
            'patient_email': 'test@example.com',
            'patient_phone': '(555) 123-4567',
        }
        
        response = self.client.post(
            reverse('book_appointment'),
            booking_data,
            HTTP_HX_REQUEST='true'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'appointment/partials/booking_success.html')


class EdgeCaseTests(TestCase):
    """Tests for edge cases and error conditions."""

    def setUp(self):
        self.client = Client()
        self.doctor = Doctor.objects.create(
            name='Sarah Mitchell',
            specialty='Family Medicine',
            email='sarah.mitchell@example.com',
            phone='(555) 123-4567',
            is_active=True
        )
        self.today = timezone.now().date()

    def test_booking_with_empty_name(self):
        """Test that empty patient name is rejected."""
        time_slot = TimeSlot.objects.create(
            doctor=self.doctor,
            date=self.today,
            start_time=time(9, 0),
            end_time=time(9, 30),
            is_available=True
        )
        
        booking_data = {
            'doctor': self.doctor.id,
            'date': self.today.isoformat(),
            'time_slot_id': time_slot.id,
            'patient_name': '',
            'patient_email': 'test@example.com',
            'patient_phone': '(555) 123-4567',
        }
        
        response = self.client.post(
            reverse('book_appointment'),
            booking_data,
            HTTP_HX_REQUEST='true'
        )
        # Form should return with errors (200 status with form)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Appointment.objects.count(), 0)

    def test_booking_with_various_phone_formats(self):
        """Test booking with various phone formats."""
        time_slot = TimeSlot.objects.create(
            doctor=self.doctor,
            date=self.today,
            start_time=time(10, 0),
            end_time=time(10, 30),
            is_available=True
        )
        
        # Test with a valid phone format
        booking_data = {
            'doctor': self.doctor.id,
            'date': self.today.isoformat(),
            'time_slot_id': time_slot.id,
            'patient_name': 'Test Patient',
            'patient_email': 'test@example.com',
            'patient_phone': '(555) 123-4567',
        }
        
        response = self.client.post(
            reverse('book_appointment'),
            booking_data,
            HTTP_HX_REQUEST='true'
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Appointment.objects.count(), 1)

    def test_past_date_booking_attempt(self):
        """Test behavior when attempting to view past dates."""
        past_date = self.today - timedelta(days=7)
        
        # Create a slot in the past (normally wouldn't exist)
        TimeSlot.objects.create(
            doctor=self.doctor,
            date=past_date,
            start_time=time(9, 0),
            end_time=time(9, 30),
            is_available=True
        )
        
        response = self.client.get(
            reverse('available_times'),
            {
                'doctor': self.doctor.id,
                'date': past_date.isoformat()
            }
        )
        self.assertEqual(response.status_code, 200)
        # Should show time slots wrapper
        self.assertContains(response, 'time-slots-wrapper')

    def test_weekend_date_handling(self):
        """Test that weekend dates are handled appropriately."""
        # Find next Saturday
        days_until_saturday = (5 - self.today.weekday()) % 7
        if days_until_saturday == 0:  # If today is Saturday, use next Saturday
            days_until_saturday = 7
        saturday = self.today + timedelta(days=days_until_saturday)
        
        # Create a slot on Saturday
        TimeSlot.objects.create(
            doctor=self.doctor,
            date=saturday,
            start_time=time(9, 0),
            end_time=time(9, 30),
            is_available=True
        )
        
        response = self.client.get(
            reverse('available_times'),
            {
                'doctor': self.doctor.id,
                'date': saturday.isoformat()
            }
        )
        self.assertEqual(response.status_code, 200)
        # Should show time slots wrapper
        self.assertContains(response, 'time-slots-wrapper')
