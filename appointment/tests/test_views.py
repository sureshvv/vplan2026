from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from datetime import time, date, timedelta
import json

from appointment.models import Doctor, TimeSlot, Appointment


class LandingPageViewTests(TestCase):
    """Tests for the landing page view."""

    def setUp(self):
        self.client = Client()
        self.doctor = Doctor.objects.create(
            name='Sarah Mitchell',
            specialty='Family Medicine',
            email='sarah.mitchell@example.com',
            phone='(555) 123-4567',
            is_active=True
        )

    def test_landing_page_status_code(self):
        """Test that landing page returns 200 status code."""
        response = self.client.get(reverse('landing_page'))
        self.assertEqual(response.status_code, 200)

    def test_landing_page_template(self):
        """Test that landing page uses correct template."""
        response = self.client.get(reverse('landing_page'))
        self.assertTemplateUsed(response, 'appointment/landing_page.html')
        self.assertTemplateUsed(response, 'base.html')

    def test_landing_page_context(self):
        """Test that landing page has correct context data."""
        response = self.client.get(reverse('landing_page'))
        self.assertIn('doctors', response.context)
        self.assertIn('default_doctor', response.context)
        self.assertIn('form', response.context)

    def test_landing_page_shows_active_doctors(self):
        """Test that landing page only shows active doctors."""
        Doctor.objects.create(
            name='Inactive Doctor',
            specialty='Surgery',
            email='inactive@example.com',
            phone='(555) 000-0000',
            is_active=False
        )
        response = self.client.get(reverse('landing_page'))
        doctors = response.context['doctors']
        self.assertEqual(len(doctors), 1)
        self.assertEqual(doctors[0].name, 'Sarah Mitchell')


class AvailableDatesViewTests(TestCase):
    """Tests for the available dates view."""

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
        # Create available time slot
        TimeSlot.objects.create(
            doctor=self.doctor,
            date=self.today,
            start_time=time(9, 0),
            end_time=time(9, 30),
            is_available=True
        )

    def test_available_dates_status_code(self):
        """Test that available dates view returns 200."""
        response = self.client.get(
            reverse('available_dates'),
            {'doctor': self.doctor.id}
        )
        self.assertEqual(response.status_code, 200)

    def test_available_dates_requires_doctor(self):
        """Test that available dates requires doctor parameter."""
        response = self.client.get(reverse('available_dates'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Please select a doctor')

    def test_available_dates_invalid_doctor(self):
        """Test that available dates returns 404 for invalid doctor."""
        response = self.client.get(
            reverse('available_dates'),
            {'doctor': 99999}
        )
        self.assertEqual(response.status_code, 404)

    def test_available_dates_shows_calendar(self):
        """Test that available dates shows calendar partial."""
        response = self.client.get(
            reverse('available_dates'),
            {'doctor': self.doctor.id}
        )
        self.assertTemplateUsed(response, 'appointment/partials/calendar.html')


class AvailableTimesViewTests(TestCase):
    """Tests for the available times view."""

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

    def test_available_times_status_code(self):
        """Test that available times view returns 200."""
        response = self.client.get(
            reverse('available_times'),
            {
                'doctor': self.doctor.id,
                'date': self.today.isoformat()
            }
        )
        self.assertEqual(response.status_code, 200)

    def test_available_times_requires_params(self):
        """Test that available times requires doctor and date parameters."""
        response = self.client.get(reverse('available_times'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Please select a date')

    def test_available_times_invalid_date(self):
        """Test that available times handles invalid date format."""
        response = self.client.get(
            reverse('available_times'),
            {
                'doctor': self.doctor.id,
                'date': 'invalid-date'
            }
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid date format')

    def test_available_times_shows_time_slots(self):
        """Test that available times shows time slots partial."""
        response = self.client.get(
            reverse('available_times'),
            {
                'doctor': self.doctor.id,
                'date': self.today.isoformat()
            }
        )
        self.assertTemplateUsed(response, 'appointment/partials/time_slots.html')
        # Check for time slot button with 9:00 AM (formatted as "09:00 AM")
        self.assertContains(response, '09:00 AM')

    def test_available_times_no_slots(self):
        """Test that available times shows message when no slots available."""
        tomorrow = self.today + timedelta(days=1)
        response = self.client.get(
            reverse('available_times'),
            {
                'doctor': self.doctor.id,
                'date': tomorrow.isoformat()
            }
        )
        self.assertContains(response, 'No available time slots')


class BookAppointmentViewTests(TestCase):
    """Tests for the book appointment view."""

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
        self.valid_data = {
            'doctor': self.doctor.id,
            'date': self.today.isoformat(),
            'time_slot_id': self.time_slot.id,
            'patient_name': 'John Doe',
            'patient_email': 'john.doe@example.com',
            'patient_phone': '(555) 111-2222',
            'patient_notes': 'Annual checkup'
        }

    def test_book_appointment_post_valid(self):
        """Test that valid appointment booking creates appointment."""
        response = self.client.post(
            reverse('book_appointment'),
            self.valid_data,
            HTTP_HX_REQUEST='true'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'appointment/partials/booking_success.html')
        
        # Check appointment was created
        self.assertEqual(Appointment.objects.count(), 1)
        appointment = Appointment.objects.first()
        self.assertEqual(appointment.patient_name, 'John Doe')

    def test_book_appointment_invalid_data(self):
        """Test that invalid data returns form with errors."""
        data = self.valid_data.copy()
        data['patient_email'] = 'invalid-email'
        response = self.client.post(
            reverse('book_appointment'),
            data,
            HTTP_HX_REQUEST='true'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'appointment/partials/booking_form.html')

    def test_book_appointment_unavailable_slot(self):
        """Test that unavailable slot cannot be booked."""
        self.time_slot.is_available = False
        self.time_slot.save()
        
        response = self.client.post(
            reverse('book_appointment'),
            self.valid_data,
            HTTP_HX_REQUEST='true'
        )
        self.assertEqual(response.status_code, 200)

    def test_book_appointment_makes_slot_unavailable(self):
        """Test that booking makes time slot unavailable."""
        self.client.post(
            reverse('book_appointment'),
            self.valid_data
        )
        
        self.time_slot.refresh_from_db()
        self.assertFalse(self.time_slot.is_available)

    def test_book_appointment_requires_post(self):
        """Test that view only accepts POST requests."""
        response = self.client.get(reverse('book_appointment'))
        self.assertEqual(response.status_code, 405)  # Method Not Allowed


class GenerateTimeSlotsViewTests(TestCase):
    """Tests for the generate time slots utility view."""

    def setUp(self):
        self.client = Client()
        self.doctor = Doctor.objects.create(
            name='Sarah Mitchell',
            specialty='Family Medicine',
            email='sarah.mitchell@example.com',
            phone='(555) 123-4567',
            is_active=True
        )

    def test_generate_slots_status_code(self):
        """Test that generate slots view returns 200."""
        response = self.client.get(reverse('generate_time_slots'))
        self.assertEqual(response.status_code, 200)

    def test_generate_slots_creates_slots(self):
        """Test that generate slots creates time slots."""
        initial_count = TimeSlot.objects.count()
        response = self.client.get(reverse('generate_time_slots'))
        
        data = json.loads(response.content)
        self.assertIn('slots_created', data)
        self.assertGreater(data['slots_created'], 0)
        self.assertGreater(TimeSlot.objects.count(), initial_count)

    def test_generate_slots_json_response(self):
        """Test that generate slots returns JSON response."""
        response = self.client.get(reverse('generate_time_slots'))
        self.assertEqual(response['Content-Type'], 'application/json')
        
        data = json.loads(response.content)
        self.assertIn('message', data)
        self.assertIn('slots_created', data)
