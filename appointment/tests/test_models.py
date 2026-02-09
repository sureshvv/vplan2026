from django.test import TestCase
from django.utils import timezone
from datetime import datetime, timedelta, time
from appointment.models import Doctor, TimeSlot, Appointment


class DoctorModelTests(TestCase):
    """Tests for the Doctor model."""

    def setUp(self):
        self.doctor = Doctor.objects.create(
            name='Sarah Mitchell',
            specialty='Family Medicine',
            email='sarah.mitchell@example.com',
            phone='(555) 123-4567',
            bio='Board-certified family medicine physician.',
            is_active=True
        )

    def test_doctor_creation(self):
        """Test that a doctor can be created successfully."""
        self.assertEqual(self.doctor.name, 'Sarah Mitchell')
        self.assertEqual(self.doctor.specialty, 'Family Medicine')
        self.assertEqual(str(self.doctor), 'Dr. Sarah Mitchell - Family Medicine')

    def test_doctor_ordering(self):
        """Test that doctors are ordered by name."""
        Doctor.objects.create(
            name='John Smith',
            specialty='Cardiology',
            email='john.smith@example.com',
            phone='(555) 987-6543',
            is_active=True
        )
        doctors = list(Doctor.objects.all())
        self.assertEqual(doctors[0].name, 'John Smith')
        self.assertEqual(doctors[1].name, 'Sarah Mitchell')

    def test_doctor_is_active_default(self):
        """Test that is_active defaults to True."""
        self.assertTrue(self.doctor.is_active)


class TimeSlotModelTests(TestCase):
    """Tests for the TimeSlot model."""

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

    def test_time_slot_creation(self):
        """Test that a time slot can be created successfully."""
        self.assertEqual(self.time_slot.doctor, self.doctor)
        self.assertEqual(self.time_slot.date, self.today)
        self.assertEqual(self.time_slot.start_time, time(9, 0))
        self.assertTrue(self.time_slot.is_available)

    def test_time_slot_str(self):
        """Test the string representation of a time slot."""
        expected = f"Sarah Mitchell - {self.today} 09:00"
        self.assertEqual(str(self.time_slot), expected)

    def test_time_slot_ordering(self):
        """Test that time slots are ordered by date and start time."""
        TimeSlot.objects.create(
            doctor=self.doctor,
            date=self.today,
            start_time=time(10, 0),
            end_time=time(10, 30),
            is_available=True
        )
        slots = list(TimeSlot.objects.all())
        self.assertEqual(slots[0].start_time, time(9, 0))
        self.assertEqual(slots[1].start_time, time(10, 0))

    def test_unique_together_constraint(self):
        """Test that duplicate time slots cannot be created."""
        with self.assertRaises(Exception):
            TimeSlot.objects.create(
                doctor=self.doctor,
                date=self.today,
                start_time=time(9, 0),
                end_time=time(9, 30),
                is_available=True
            )


class AppointmentModelTests(TestCase):
    """Tests for the Appointment model."""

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
        self.appointment = Appointment.objects.create(
            doctor=self.doctor,
            time_slot=self.time_slot,
            date=self.today,
            patient_name='John Doe',
            patient_email='john.doe@example.com',
            patient_phone='(555) 111-2222',
            patient_notes='Annual checkup',
            status='pending'
        )

    def test_appointment_creation(self):
        """Test that an appointment can be created successfully."""
        self.assertEqual(self.appointment.patient_name, 'John Doe')
        self.assertEqual(self.appointment.doctor, self.doctor)
        self.assertEqual(self.appointment.status, 'pending')

    def test_appointment_str(self):
        """Test the string representation of an appointment."""
        expected = f"John Doe - Sarah Mitchell - {self.today}"
        self.assertEqual(str(self.appointment), expected)

    def test_appointment_status_choices(self):
        """Test that status choices are valid."""
        valid_statuses = ['pending', 'confirmed', 'cancelled', 'completed']
        for status in valid_statuses:
            self.appointment.status = status
            self.appointment.save()
            self.assertEqual(self.appointment.status, status)

    def test_time_slot_becomes_unavailable(self):
        """Test that time slot becomes unavailable when appointment is created."""
        # Refresh from database
        self.time_slot.refresh_from_db()
        self.assertFalse(self.time_slot.is_available)

    def test_appointment_ordering(self):
        """Test that appointments are ordered by creation date (newest first)."""
        # Create another appointment
        time_slot2 = TimeSlot.objects.create(
            doctor=self.doctor,
            date=self.today + timedelta(days=1),
            start_time=time(10, 0),
            end_time=time(10, 30),
            is_available=True
        )
        appointment2 = Appointment.objects.create(
            doctor=self.doctor,
            time_slot=time_slot2,
            date=self.today + timedelta(days=1),
            patient_name='Jane Smith',
            patient_email='jane.smith@example.com',
            patient_phone='(555) 333-4444',
            status='pending'
        )
        
        appointments = list(Appointment.objects.all())
        # Newest first
        self.assertEqual(appointments[0].patient_name, 'Jane Smith')
        self.assertEqual(appointments[1].patient_name, 'John Doe')
