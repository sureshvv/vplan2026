from django.db import models
from django.core.validators import EmailValidator
from datetime import datetime, timedelta


class Doctor(models.Model):
    """Doctor model with profile information."""
    name = models.CharField(max_length=100)
    specialty = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    bio = models.TextField(blank=True)
    image = models.ImageField(upload_to='doctors/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"Dr. {self.name} - {self.specialty}"


class TimeSlot(models.Model):
    """Available time slots for appointments."""
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='time_slots')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_available = models.BooleanField(default=True)

    class Meta:
        ordering = ['date', 'start_time']
        unique_together = ['doctor', 'date', 'start_time']

    def __str__(self):
        return f"{self.doctor.name} - {self.date} {self.start_time.strftime('%H:%M')}"


class Appointment(models.Model):
    """Patient appointment model."""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]

    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='appointments')
    time_slot = models.ForeignKey(TimeSlot, on_delete=models.CASCADE, related_name='appointments')
    date = models.DateField()
    
    # Patient Information
    patient_name = models.CharField(max_length=100)
    patient_email = models.EmailField(validators=[EmailValidator()])
    patient_phone = models.CharField(max_length=20)
    patient_notes = models.TextField(blank=True, help_text="Any additional information for the doctor")
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.patient_name} - {self.doctor.name} - {self.date}"

    def save(self, *args, **kwargs):
        # Update time slot availability when appointment is created
        if self._state.adding:
            self.time_slot.is_available = False
            self.time_slot.save()
        super().save(*args, **kwargs)
