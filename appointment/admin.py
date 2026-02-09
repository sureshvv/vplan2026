from django.contrib import admin
from .models import Doctor, Appointment, TimeSlot


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ['name', 'specialty', 'email', 'phone', 'is_active']
    list_filter = ['specialty', 'is_active']
    search_fields = ['name', 'specialty', 'email']


@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = ['doctor', 'date', 'start_time', 'end_time', 'is_available']
    list_filter = ['doctor', 'date', 'is_available']
    date_hierarchy = 'date'


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['patient_name', 'doctor', 'date', 'time_slot', 'status', 'created_at']
    list_filter = ['doctor', 'status', 'date']
    search_fields = ['patient_name', 'patient_email', 'patient_phone']
    date_hierarchy = 'date'
