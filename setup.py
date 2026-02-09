#!/usr/bin/env python
"""
Setup script for Doctor Appointment Booking System.
Run this to initialize the database and create sample data.
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'vplan2026.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

django.setup()

from appointment.models import Doctor, TimeSlot
from datetime import datetime, timedelta


def create_sample_doctor():
    """Create a sample doctor if none exists."""
    doctor, created = Doctor.objects.get_or_create(
        name='Sarah Mitchell',
        defaults={
            'specialty': 'Family Medicine',
            'email': 'sarah.mitchell@example.com',
            'phone': '(555) 123-4567',
            'bio': 'Dr. Sarah Mitchell is a board-certified family medicine physician with over 15 years of experience providing comprehensive healthcare to patients of all ages. She completed her medical degree at Johns Hopkins University and her residency at Mayo Clinic. Her approach combines evidence-based medicine with personalized care.',
            'is_active': True
        }
    )
    
    if created:
        print(f"✓ Created doctor: Dr. {doctor.name}")
    else:
        print(f"✓ Doctor already exists: Dr. {doctor.name}")
    
    return doctor


def generate_time_slots(doctor):
    """Generate time slots for the next 14 days."""
    today = datetime.now().date()
    slots_created = 0
    
    # Delete existing future slots
    TimeSlot.objects.filter(doctor=doctor, date__gte=today).delete()
    
    for day_offset in range(14):
        date = today + timedelta(days=day_offset)
        
        # Skip weekends
        if date.weekday() >= 5:
            continue
        
        # Generate slots from 9 AM to 5 PM (30-minute intervals)
        for hour in range(9, 17):
            for minute in [0, 30]:
                start_time = datetime.strptime(f"{hour:02d}:{minute:02d}", "%H:%M").time()
                end_time = (datetime.combine(date, start_time) + timedelta(minutes=30)).time()
                
                slot, created = TimeSlot.objects.get_or_create(
                    doctor=doctor,
                    date=date,
                    start_time=start_time,
                    defaults={
                        'end_time': end_time,
                        'is_available': True
                    }
                )
                
                if created:
                    slots_created += 1
    
    print(f"✓ Created {slots_created} time slots")
    return slots_created


def main():
    print("=" * 60)
    print("Doctor Appointment Booking System - Setup")
    print("=" * 60)
    print()
    
    # Create sample doctor
    doctor = create_sample_doctor()
    
    # Generate time slots
    slots = generate_time_slots(doctor)
    
    print()
    print("=" * 60)
    print("Setup complete!")
    print("=" * 60)
    print()
    print("You can now run the server with:")
    print("  python manage.py runserver")
    print()
    print("Visit http://127.0.0.1:8000/ to see the landing page")
    print("Admin panel: http://127.0.0.1:8000/admin/")
    print()


if __name__ == '__main__':
    main()
