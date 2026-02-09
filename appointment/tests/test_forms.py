from django.test import TestCase
from django.utils import timezone
from datetime import time, date
from appointment.forms import AppointmentForm, DateSelectionForm
from appointment.models import Doctor, TimeSlot


class AppointmentFormTests(TestCase):
    """Tests for the AppointmentForm."""

    def setUp(self):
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

    def test_form_valid_data(self):
        """Test that form is valid with correct data."""
        form = AppointmentForm(data=self.valid_data)
        self.assertTrue(form.is_valid())

    def test_form_missing_required_fields(self):
        """Test that form is invalid when required fields are missing."""
        required_fields = ['patient_name', 'patient_email', 'patient_phone']
        for field in required_fields:
            data = self.valid_data.copy()
            data[field] = ''
            form = AppointmentForm(data=data)
            self.assertFalse(form.is_valid())
            self.assertIn(field, form.errors)

    def test_form_invalid_email(self):
        """Test that form rejects invalid email."""
        data = self.valid_data.copy()
        data['patient_email'] = 'invalid-email'
        form = AppointmentForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('patient_email', form.errors)

    def test_form_unavailable_time_slot(self):
        """Test that form rejects unavailable time slot."""
        # Make time slot unavailable
        self.time_slot.is_available = False
        self.time_slot.save()
        
        form = AppointmentForm(data=self.valid_data)
        self.assertFalse(form.is_valid())
        self.assertIn('__all__', form.errors)

    def test_form_nonexistent_time_slot(self):
        """Test that form rejects non-existent time slot."""
        data = self.valid_data.copy()
        data['time_slot_id'] = 99999
        form = AppointmentForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('__all__', form.errors)

    def test_form_widget_classes(self):
        """Test that form widgets have correct CSS classes."""
        form = AppointmentForm()
        self.assertIn('rounded-lg', form.fields['patient_name'].widget.attrs.get('class', ''))
        self.assertIn('focus:ring-teal-500', form.fields['patient_email'].widget.attrs.get('class', ''))


class DateSelectionFormTests(TestCase):
    """Tests for the DateSelectionForm."""

    def setUp(self):
        self.doctor = Doctor.objects.create(
            name='Sarah Mitchell',
            specialty='Family Medicine',
            email='sarah.mitchell@example.com',
            phone='(555) 123-4567',
            is_active=True
        )

    def test_form_has_doctor_field(self):
        """Test that form has doctor selection field."""
        form = DateSelectionForm()
        self.assertIn('doctor', form.fields)

    def test_form_doctor_queryset(self):
        """Test that form only shows active doctors."""
        # Create inactive doctor
        Doctor.objects.create(
            name='Inactive Doctor',
            specialty='Surgery',
            email='inactive@example.com',
            phone='(555) 000-0000',
            is_active=False
        )
        
        form = DateSelectionForm()
        doctor_choices = list(form.fields['doctor'].queryset)
        self.assertEqual(len(doctor_choices), 1)
        self.assertEqual(doctor_choices[0].name, 'Sarah Mitchell')

    def test_form_htmx_attributes(self):
        """Test that doctor field has HTMX attributes."""
        form = DateSelectionForm()
        widget = form.fields['doctor'].widget
        self.assertEqual(widget.attrs.get('hx-get'), '/available-dates/')
        self.assertEqual(widget.attrs.get('hx-target'), '#calendar-container')
