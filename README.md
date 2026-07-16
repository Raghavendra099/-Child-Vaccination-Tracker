# Child Vaccination Management System

A Django-based web application for managing child vaccination records, bookings, and doctor assignments. This system provides role-based access for admins, doctors, and patients to streamline the vaccination process.

## Features

- **Role-Based Access Control**: Three user types with distinct permissions:
  - **Admin**: Manage doctors, patients, vaccinations, and booking assignments
  - **Doctor**: View assigned bookings and vaccination records
  - **Patient**: Book vaccinations and view their vaccination history

- **Vaccination Management**: 
  - Add, edit, and delete vaccinations
  - Store vaccination details (name, description, dosage)
  - View vaccination history

- **Booking System**:
  - Patients can book vaccination appointments
  - Admins can assign doctors to bookings
  - Doctors can accept or reject bookings
  - Track booking status (pending, approved, completed)

- **Dashboard Views**:
  - Admin dashboard with overview of doctors, patients, and bookings
  - Doctor dashboard for managing assigned bookings
  - Patient dashboard for viewing personal bookings

- **Authentication & Authorization**:
  - User registration for doctors and patients
  - Secure login with role-based redirection
  - Session management

- **Push Notifications**: Firebase integration for notifications

## Technology Stack

- **Backend**: Django 5.0.2
- **Database**: SQLite3
- **Frontend**: HTML/CSS/JavaScript
- **Authentication**: Django built-in auth system with custom user model
- **Notifications**: Firebase Cloud Messaging

## Installation

### Prerequisites
- Python 3.8+
- pip (Python package manager)
- Virtual environment (recommended)

### Setup Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Child
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install django
   ```

4. **Apply migrations**
   ```bash
   python manage.py migrate
   ```

5. **Create a superuser (admin)**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

   The application will be available at `http://localhost:8000`

## Project Structure

```
child_vaccination/          # Main Django project
├── settings.py            # Project settings and configuration
├── urls.py                # Main URL routing
├── wsgi.py               # WSGI configuration
└── asgi.py               # ASGI configuration

child/                     # Main app
├── models.py             # Database models
├── views.py              # View functions and logic
├── urls.py               # App URL routing
├── admin.py              # Django admin configuration
├── templates/            # HTML templates
│   ├── index.html
│   ├── login.html
│   ├── register_doctor.html
│   ├── register_patient.html
│   ├── admin_dashboard.html
│   ├── doctor_dashboard.html
│   ├── patient_dashboard.html
│   ├── add_vaccination.html
│   ├── edit_vaccination.html
│   ├── list_vaccinations.html
│   ├── book_vaccination.html
│   ├── booking_history.html
│   └── unauthorized.html
└── migrations/           # Database migrations

static/                    # Static files
└── firebase-messaging-sw.js

db.sqlite3                 # SQLite database
manage.py                  # Django management script
```

## Database Models

### CustomUser
Custom user model extending Django's AbstractUser with role-based access:
- **role**: admin, doctor, or patient
- **username, email, password**: Standard user fields

### Vaccination
Vaccination records:
- **name**: Vaccine name
- **description**: Detailed description
- **dosage**: Dosage information
- **created_at**: Timestamp

### VaccinationBooking
Booking management:
- **patient**: Foreign key to CustomUser (patient)
- **vaccination**: Foreign key to Vaccination
- **booking_date**: Scheduled date
- **assigned_doctor**: Foreign key to assigned doctor
- **status**: pending, approved, or completed
- **created_at**: Timestamp

## Key Endpoints

### Authentication
- `GET /` - Home page
- `POST /register/doctor/` - Doctor registration
- `POST /register/patient/` - Patient registration
- `POST /login/` - User login
- `GET /logout/` - User logout

### Dashboards
- `GET /dashboard/doctor/` - Doctor dashboard
- `GET /dashboard/patient/` - Patient dashboard
- `GET /admin_dashboard/` - Admin dashboard

### Vaccination Management
- `GET /vaccinations/` - List all vaccinations
- `POST /add-vaccination/` - Add new vaccination
- `POST /vaccination/edit/<id>/` - Edit vaccination
- `DELETE /vaccination/delete/<id>/` - Delete vaccination

### Booking Management
- `POST /book/` - Book vaccination
- `GET /my-bookings/` - View user's bookings
- `POST /booking/<id>/approve/` - Approve booking
- `POST /booking/<id>/reject/` - Reject booking
- `POST /doctor/accept/<id>/` - Doctor accept booking
- `POST /admin/book-vaccination/` - Admin manage bookings

## Usage

### Admin Workflow
1. Login with admin credentials
2. Access admin dashboard
3. View all doctors, patients, and bookings
4. Assign doctors to pending bookings
5. Manage vaccinations (add/edit/delete)

### Doctor Workflow
1. Register as a doctor
2. Login with doctor credentials
3. View dashboard with assigned bookings
4. Accept or reject bookings
5. Complete vaccination records

### Patient Workflow
1. Register as a patient
2. Login with patient credentials
3. Access patient dashboard
4. Browse available vaccinations
5. Book vaccination appointments
6. View booking history

## Configuration

Update `child_vaccination/settings.py` to configure:
- Database settings
- Installed apps
- Middleware
- Static files location
- Secret key (change in production)

## Security Considerations

⚠️ **Important for Production**:
- Change `SECRET_KEY` in settings.py
- Set `DEBUG = False`
- Configure `ALLOWED_HOSTS`
- Use environment variables for sensitive data
- Set up HTTPS
- Use a production database (PostgreSQL, MySQL)
- Configure proper CORS and CSRF settings

## Firebase Setup

To enable push notifications:
1. Create a Firebase project
2. Add your Firebase configuration to settings
3. Place Firebase service account credentials appropriately
4. Update `firebase-messaging-sw.js` with your project config

## Development

### Running Tests
```bash
python manage.py test
```

### Creating Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Django Admin
Access Django admin at `http://localhost:8000/admin/` with superuser credentials

## Troubleshooting

- **401 Unauthorized**: Check if you're logged in and have proper role permissions
- **Database errors**: Run `python manage.py migrate`
- **Static files not loading**: Run `python manage.py collectstatic`
- **Port already in use**: Use `python manage.py runserver 8001` for different port

## Future Enhancements

- Email notifications for bookings
- SMS reminders for vaccination dates
- Medical record upload functionality
- Vaccination schedule templates
- Analytics dashboard
- Multi-language support
- Mobile app integration

## License

This project is proprietary and confidential.

## Support

For issues or questions, please contact the development team.
