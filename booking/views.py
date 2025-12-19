from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q
from datetime import datetime, timedelta, time
from .models import Doctor, Patient, Appointment, DoctorSchedule

def home(request):
    doctors = Doctor.objects.filter(is_available=True)[:6]
    specializations = Doctor.SPECIALIZATION_CHOICES
    return render(request, 'booking/home.html', {
        'doctors': doctors,
        'specializations': specializations
    })

def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        phone = request.POST.get('phone')
        user_type = request.POST.get('user_type')
        
        if password != password2:
            messages.error(request, 'Passwords do not match')
            return redirect('register')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
            return redirect('register')
        
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )
        
        if user_type == 'patient':
            Patient.objects.create(user=user, phone=phone)
        elif user_type == 'doctor':
            specialization = request.POST.get('specialization')
            Doctor.objects.create(
                user=user,
                phone=phone,
                specialization=specialization
            )
        
        messages.success(request, 'Registration successful! Please login.')
        return redirect('login')
    
    return render(request, 'booking/register.html', {
        'specializations': Doctor.SPECIALIZATION_CHOICES
    })

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name}!')
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password')
    
    return render(request, 'booking/login.html')

def user_logout(request):
    logout(request)
    messages.success(request, 'Logged out successfully')
    return redirect('home')

def doctors_list(request):
    doctors = Doctor.objects.filter(is_available=True)
    specialization = request.GET.get('specialization')
    search = request.GET.get('search')
    
    if specialization:
        doctors = doctors.filter(specialization=specialization)
    
    if search:
        doctors = doctors.filter(
            Q(user__first_name__icontains=search) |
            Q(user__last_name__icontains=search) |
            Q(specialization__icontains=search)
        )
    
    return render(request, 'booking/doctors_list.html', {
        'doctors': doctors,
        'specializations': Doctor.SPECIALIZATION_CHOICES
    })

def doctor_detail(request, doctor_id):
    doctor = get_object_or_404(Doctor, id=doctor_id)
    schedules = doctor.schedules.filter(is_available=True)
    return render(request, 'booking/doctor_detail.html', {
        'doctor': doctor,
        'schedules': schedules
    })

@login_required
def book_appointment(request, doctor_id):
    doctor = get_object_or_404(Doctor, id=doctor_id)
    
    try:
        patient = request.user.patient
    except Patient.DoesNotExist:
        messages.error(request, 'Only patients can book appointments')
        return redirect('doctor_detail', doctor_id=doctor_id)
    
    if request.method == 'POST':
        date_str = request.POST.get('date')
        time_str = request.POST.get('time')
        reason = request.POST.get('reason')
        
        appointment_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        appointment_time = datetime.strptime(time_str, '%H:%M').time()
        
        if Appointment.objects.filter(doctor=doctor, date=appointment_date, time=appointment_time).exists():
            messages.error(request, 'This time slot is already booked')
            return redirect('book_appointment', doctor_id=doctor_id)
        
        Appointment.objects.create(
            patient=patient,
            doctor=doctor,
            date=appointment_date,
            time=appointment_time,
            reason=reason,
            status='pending'
        )
        
        messages.success(request, 'Appointment booked successfully!')
        return redirect('my_appointments')
    
    return render(request, 'booking/book_appointment.html', {
        'doctor': doctor
    })

@login_required
def my_appointments(request):
    try:
        patient = request.user.patient
        appointments = Appointment.objects.filter(patient=patient).order_by('-date', '-time')
        user_type = 'patient'
    except Patient.DoesNotExist:
        try:
            doctor = request.user.doctor
            appointments = Appointment.objects.filter(doctor=doctor).order_by('-date', '-time')
            user_type = 'doctor'
        except Doctor.DoesNotExist:
            messages.error(request, 'User profile not found')
            return redirect('home')
    
    return render(request, 'booking/my_appointments.html', {
        'appointments': appointments,
        'user_type': user_type
    })

@login_required
def cancel_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    
    try:
        patient = request.user.patient
        if appointment.patient != patient:
            messages.error(request, 'Unauthorized access')
            return redirect('my_appointments')
    except Patient.DoesNotExist:
        messages.error(request, 'Only patients can cancel appointments')
        return redirect('my_appointments')
    
    if appointment.status == 'completed':
        messages.error(request, 'Cannot cancel completed appointments')
    elif appointment.status == 'cancelled':
        messages.error(request, 'Appointment already cancelled')
    else:
        appointment.status = 'cancelled'
        appointment.save()
        messages.success(request, 'Appointment cancelled successfully')
    
    return redirect('my_appointments')

@login_required
def update_appointment_status(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    
    try:
        doctor = request.user.doctor
        if appointment.doctor != doctor:
            messages.error(request, 'Unauthorized access')
            return redirect('my_appointments')
    except Doctor.DoesNotExist:
        messages.error(request, 'Only doctors can update appointments')
        return redirect('my_appointments')
    
    if request.method == 'POST':
        status = request.POST.get('status')
        notes = request.POST.get('notes', '')
        
        appointment.status = status
        appointment.notes = notes
        appointment.save()
        
        messages.success(request, 'Appointment updated successfully')
    
    return redirect('my_appointments')

@login_required
def profile(request):
    try:
        patient = request.user.patient
        user_type = 'patient'
        profile_obj = patient
    except Patient.DoesNotExist:
        try:
            doctor = request.user.doctor
            user_type = 'doctor'
            profile_obj = doctor
        except Doctor.DoesNotExist:
            messages.error(request, 'Profile not found')
            return redirect('home')
    
    return render(request, 'booking/profile.html', {
        'profile': profile_obj,
        'user_type': user_type
    })