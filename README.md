# Doctor Appointment Booking System

A modern, responsive landing page for a doctor's office with online appointment booking functionality. Built with Django, Tailwind CSS, and HTMX for a smooth, interactive user experience.

## Features

- **Modern Landing Page**: Clean, professional design with hero section, services, testimonials
- **Online Appointment Booking**: Interactive date and time selection widgets
- **HTMX Integration**: Dynamic updates without page reloads
- **Responsive Design**: Works seamlessly on desktop, tablet, and mobile
- **Doctor Profiles**: Multiple doctor support with specialty information
- **Time Slot Management**: Automatic availability tracking
- **Email Notifications**: Confirmation emails for bookings

## Tech Stack

- **Backend**: Django 5.0+
- **Frontend**: Tailwind CSS (CDN)
- **Interactivity**: HTMX
- **Database**: SQLite (default)
- **Icons**: Font Awesome

## Quick Start

### 1. Clone and Setup

```bash
cd vplan2026
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run Migrations

```bash
python manage.py migrate
```

### 5. Create Superuser (Optional)

```bash
python manage.py createsuperuser
```

### 6. Generate Sample Data

```bash
python manage.py shell -c "
from appointment.models import Doctor
Doctor.objects.get_or_create(
    name='Sarah Mitchell',
    defaults={
        'specialty': 'Family Medicine',
        'email': 'sarah.mitchell@example.com',
        'phone': '(555) 123-4567',
        'bio': 'Board-certified family medicine physician with over 15 years of experience.',
        'is_active': True
    }
)
print('Sample doctor created!')
"
```

### 7. Generate Time Slots

Visit `http://127.0.0.1:8000/generate-slots/` to create available appointment slots.

### 8. Run Development Server

```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000/` to see the landing page.

## Project Structure

```
vplan2026/
├── vplan2026/      # Project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── appointment/             # Main app
│   ├── models.py           # Doctor, Appointment, TimeSlot models
│   ├── views.py            # HTMX-enabled views
│   ├── forms.py            # Appointment forms
│   ├── urls.py             # URL routing
│   └── templates/
│       └── appointment/
│           ├── landing_page.html
│           └── partials/   # HTMX partials
├── templates/
│   └── base.html           # Base template
├── static/                 # Static files
├── manage.py
└── requirements.txt
```

## Usage

### Admin Panel

Access the admin panel at `/admin/` to manage:
- Doctors
- Appointments
- Time Slots

### Booking Flow

1. User selects a doctor from the dropdown
2. HTMX loads available dates in the calendar
3. User clicks on an available date
4. HTMX loads available time slots for that date
5. User selects a time slot
6. User fills in personal information
7. Form submits via HTMX
8. Success message displayed

### Customization

#### Adding More Doctors

```python
from appointment.models import Doctor

Doctor.objects.create(
    name='John Smith',
    specialty='Cardiology',
    email='john.smith@example.com',
    phone='(555) 987-6543',
    bio='Experienced cardiologist specializing in preventive heart care.',
    is_active=True
)
```

#### Modifying Time Slots

Edit the `generate_time_slots` view in `appointment/views.py` to change:
- Appointment duration (default: 30 minutes)
- Working hours (default: 9 AM - 5 PM)
- Days of operation

## Deployment

### Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
DEBUG=False
SECRET_KEY=your-production-secret-key
ALLOWED_HOSTS=yourdomain.com
```

### Collect Static Files

```bash
python manage.py collectstatic
```

### Production Server

Use Gunicorn or uWSGI with Nginx:

```bash
gunicorn vplan2026.wsgi:application
```

## Test Data & Fixtures

The project includes pre-built test data fixtures for development and testing:

### Available Fixtures

```
appointment/fixtures/
├── doctors.json        # 4 doctors (3 active, 1 inactive)
├── timeslots.json      # 20 time slots for different dates
├── appointments.json   # 5 sample appointments
└── test_data.json      # Combined fixture with all data
```

### Loading Fixtures

```bash
# Load all test data at once
python manage.py loaddata test_data

# Or load individual fixtures
python manage.py loaddata doctors
python manage.py loaddata timeslots
python manage.py loaddata appointments
```

### Fixture Data Overview

**Doctors:**
- Dr. Sarah Mitchell (Family Medicine) - Active
- Dr. James Wilson (Cardiology) - Active
- Dr. Emily Chen (Pediatrics) - Active
- Dr. Robert Taylor (Orthopedics) - Inactive

**Time Slots:**
- Multiple slots for Feb 10-12, 2024
- 30-minute intervals from 9 AM to 5 PM
- Mix of available and unavailable slots

**Appointments:**
- Various statuses: pending, confirmed, cancelled
- Different patients and doctors
- Sample notes and contact information

### Creating Your Own Fixtures

```bash
# Export current database to fixture
python manage.py dumpdata appointment --indent 2 > appointment/fixtures/my_data.json

# Export specific models
python manage.py dumpdata appointment.doctor --indent 2 > doctors.json
```

### Management Commands

```bash
# Load test data using custom command
python manage.py load_test_data

# Generate time slots for doctors
python manage.py generate_slots

# Generate slots with custom options
python manage.py generate_slots --days 30 --start-hour 8 --end-hour 18

# Generate slots for specific doctor
python manage.py generate_slots --doctor 1
```

## Testing

The project includes comprehensive test coverage with 52 tests:

### Run All Tests

```bash
python manage.py test appointment.tests
```

### Run with Fixtures

```bash
# Load test data before running tests
python manage.py loaddata test_data
python manage.py test appointment.tests
```

### Run with Verbosity

```bash
python manage.py test appointment.tests --verbosity=2
```

### Test Coverage

```bash
pip install coverage
coverage run --source='.' manage.py test appointment.tests
coverage report
```

### Test Structure

```
appointment/tests/
├── __init__.py
├── test_models.py      # Model tests (Doctor, TimeSlot, Appointment)
├── test_forms.py       # Form validation tests
├── test_views.py       # View and HTMX endpoint tests
└── test_integration.py # End-to-end booking flow tests
```

### Key Test Cases

- **Model Tests**: Creation, ordering, string representations, constraints
- **Form Tests**: Validation, required fields, widget attributes
- **View Tests**: Status codes, templates, HTMX responses
- **Integration Tests**: Complete booking flow, edge cases

## Screenshots

The landing page includes:
- Hero section with doctor profile
- Services grid
- Testimonials
- Interactive appointment booking widget
- Contact information

## License

MIT License - feel free to use for your projects!
