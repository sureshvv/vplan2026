from django import forms
from .models import Appointment, Doctor
from datetime import datetime, timedelta


class AppointmentForm(forms.ModelForm):
    """Form for booking appointments."""
    
    # Hidden fields that will be set via HTMX
    doctor = forms.ModelChoiceField(
        queryset=Doctor.objects.filter(is_active=True),
        widget=forms.HiddenInput(),
        required=True
    )
    date = forms.DateField(
        widget=forms.HiddenInput(),
        required=True
    )
    time_slot_id = forms.IntegerField(
        widget=forms.HiddenInput(),
        required=True
    )
    
    class Meta:
        model = Appointment
        fields = ['patient_name', 'patient_email', 'patient_phone', 'patient_notes', 
                  'doctor', 'date', 'time_slot_id']
        widgets = {
            'patient_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-lg border border-gray-300 focus:ring-2 focus:ring-teal-500 focus:border-transparent transition-all',
                'placeholder': 'Your full name'
            }),
            'patient_email': forms.EmailInput(attrs={
                'class': 'w-full px-4 py-3 rounded-lg border border-gray-300 focus:ring-2 focus:ring-teal-500 focus:border-transparent transition-all',
                'placeholder': 'your.email@example.com'
            }),
            'patient_phone': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-lg border border-gray-300 focus:ring-2 focus:ring-teal-500 focus:border-transparent transition-all',
                'placeholder': '+1 (555) 123-4567'
            }),
            'patient_notes': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 rounded-lg border border-gray-300 focus:ring-2 focus:ring-teal-500 focus:border-transparent transition-all resize-none',
                'placeholder': 'Any specific concerns or symptoms you\'d like to discuss...',
                'rows': 4
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        time_slot_id = cleaned_data.get('time_slot_id')
        
        if time_slot_id:
            from .models import TimeSlot
            try:
                time_slot = TimeSlot.objects.get(id=time_slot_id)
                if not time_slot.is_available:
                    raise forms.ValidationError("This time slot is no longer available. Please select another time.")
                cleaned_data['time_slot'] = time_slot
            except TimeSlot.DoesNotExist:
                raise forms.ValidationError("Invalid time slot selected.")
        
        return cleaned_data


class DateSelectionForm(forms.Form):
    """Form for selecting appointment date."""
    doctor = forms.ModelChoiceField(
        queryset=Doctor.objects.filter(is_active=True),
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-3 rounded-lg border border-gray-300 focus:ring-2 focus:ring-teal-500 focus:border-transparent transition-all',
            'hx-get': '/available-dates/',
            'hx-target': '#calendar-container',
            'hx-trigger': 'change'
        })
    )
    selected_date = forms.DateField(
        widget=forms.HiddenInput(),
        required=False
    )
