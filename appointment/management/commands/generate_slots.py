#!/usr/bin/env python
"""
Management command to generate time slots for doctors.
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta

from appointment.models import Doctor, TimeSlot


class Command(BaseCommand):
    help = 'Generate time slots for all active doctors'

    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=14,
            help='Number of days to generate slots for (default: 14)'
        )
        parser.add_argument(
            '--start-hour',
            type=int,
            default=9,
            help='Start hour (default: 9)'
        )
        parser.add_argument(
            '--end-hour',
            type=int,
            default=17,
            help='End hour (default: 17)'
        )
        parser.add_argument(
            '--duration',
            type=int,
            default=30,
            help='Slot duration in minutes (default: 30)'
        )
        parser.add_argument(
            '--doctor',
            type=int,
            help='Doctor ID to generate slots for (default: all active doctors)'
        )

    def handle(self, *args, **options):
        days = options['days']
        start_hour = options['start_hour']
        end_hour = options['end_hour']
        duration = options['duration']
        doctor_id = options.get('doctor')
        
        # Get doctors
        if doctor_id:
            doctors = Doctor.objects.filter(id=doctor_id, is_active=True)
            if not doctors.exists():
                self.stdout.write(
                    self.style.ERROR(f'Doctor with ID {doctor_id} not found or inactive')
                )
                return
        else:
            doctors = Doctor.objects.filter(is_active=True)
        
        if not doctors.exists():
            self.stdout.write(
                self.style.ERROR('No active doctors found')
            )
            return
        
        today = timezone.now().date()
        total_created = 0
        
        for doctor in doctors:
            slots_created = self._generate_slots_for_doctor(
                doctor, today, days, start_hour, end_hour, duration
            )
            total_created += slots_created
            self.stdout.write(
                f'Created {slots_created} slots for Dr. {doctor.name}'
            )
        
        self.stdout.write(
            self.style.SUCCESS(f'Total slots created: {total_created}')
        )
    
    def _generate_slots_for_doctor(self, doctor, start_date, days, start_hour, end_hour, duration):
        """Generate time slots for a single doctor."""
        from datetime import datetime, time as dt_time, timedelta as dt_timedelta
        
        slots_created = 0
        
        for day_offset in range(days):
            date = start_date + timedelta(days=day_offset)
            
            # Skip weekends
            if date.weekday() >= 5:
                continue
            
            # Generate slots
            for hour in range(start_hour, end_hour):
                for minute in [0, 30]:
                    if duration == 30:
                        start_time = dt_time(hour, minute)
                        end_time = (datetime.combine(date, start_time) + dt_timedelta(minutes=30)).time()
                    else:
                        start_time = dt_time(hour, 0)
                        end_time = (datetime.combine(date, start_time) + dt_timedelta(minutes=duration)).time()
                    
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
        
        return slots_created
