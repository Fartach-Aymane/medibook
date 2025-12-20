# MediBook - Doctor Appointment Booking System

A Django-based web application for booking medical appointments with doctors.

## Features

- **User Registration & Authentication**: Separate registration for patients and doctors
- **Doctor Profiles**: Detailed profiles with specialization, experience, and fees
- **Appointment Booking**: Easy booking system with date and time selection
- **Appointment Management**: View, confirm, and cancel appointments
- **Search & Filter**: Find doctors by name or specialization
- **Responsive Design**: Modern, mobile-friendly interface

## Technologies Used

- Python 3.x
- Django 4.x
- SQLite Database
- HTML/CSS
- Font Awesome Icons

## Installation

1. Clone the repository
```bash
git clone https://github.com/yourusername/medibook.git
cd medibook
```

2. Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate  # On Windows
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

4. Run migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

5. Create superuser
```bash
python manage.py createsuperuser
```

6. Run the server
```bash
python manage.py runserver
```

7. Access the application at `http://127.0.0.1:8000/`

## Usage

### For Patients:
1. Register as a patient
2. Browse available doctors
3. Book appointments
4. Manage your appointments

### For Doctors:
1. Register as a doctor with specialization
2. View appointment requests
3. Confirm or manage appointments
4. Update profile information

## Screenshots

(Add screenshots of your app here)

## Future Enhancements

- Email notifications
- Payment integration
- Video consultation
- Prescription management
- Medical history tracking

## License

MIT License by Fartach Aymane

## Contact

Fartach Aymane - fartachayman@gmail.com