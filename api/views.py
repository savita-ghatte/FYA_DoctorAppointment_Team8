import jwt
import datetime
from django.db import models
from django.db.models import Avg
from django.conf import settings
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import EmailMultiAlternatives

class DocXCareTokenGenerator(PasswordResetTokenGenerator):
    def _make_hash_value(self, user, timestamp):
        password = getattr(user, 'password', '') or ''
        email = getattr(user, 'email', '') or ''
        return f"{user.pk}{password}{timestamp}{email}"

docxcare_token_generator = DocXCareTokenGenerator()
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
import secrets
import string
from .models import Patient, Doctor, Admin, Department, Appointment, Review, Notification, Conversation, Message, DigitalPrescription, DigitalPrescriptionMedicine, PatientVitals, PasswordResetRequest, SPECIALIZATION_TO_DEPARTMENT, SPECIALIZATION_CHOICES, AVAILABILITY_CHOICES
from .serializers import PatientSerializer, DoctorSerializer, AdminSerializer, DepartmentSerializer, AppointmentSerializer, ConversationSerializer, MessageSerializer, DigitalPrescriptionSerializer, DigitalPrescriptionMedicineSerializer, PatientVitalsSerializer, PasswordResetRequestSerializer
from .permissions import IsPatient, IsDoctor, IsAdminUser
from rest_framework.permissions import IsAuthenticated, AllowAny

def generate_jwt(user_id, role):
    payload = {
        'user_id': user_id,
        'role': role,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(days=7),
        'iat': datetime.datetime.utcnow()
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')

@api_view(['POST'])
def login_view(request):
    email = request.data.get('email')
    password = request.data.get('password')
    role = request.data.get('role', 'patient')

    if not email or not password:
        return Response({'error': 'Email and password required'}, status=status.HTTP_400_BAD_REQUEST)

    user = None
    if role == 'patient':
        user = Patient.objects.filter(email=email, password=password).first()
        user_id = user.patient_id if user else None
    elif role == 'doctor':
        user = Doctor.objects.filter(email=email, password=password).first()
        user_id = user.doctor_id if user else None
    elif role == 'admin':
        user = Admin.objects.filter(email=email, password=password).first()
        user_id = user.admin_id if user else None
    else:
        return Response({'error': 'Invalid role'}, status=status.HTTP_400_BAD_REQUEST)

    if not user:
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

    # Check if this account requires password change due to admin temp password issue
    active_reset_req = PasswordResetRequest.objects.filter(email=email, requires_password_change=True, status='Approved').first()
    requires_pw_change = True if active_reset_req else False

    token = generate_jwt(user_id, role)
    return Response({
        'token': token,
        'role': role,
        'user_id': user_id,
        'requires_password_change': requires_pw_change
    })

@api_view(['POST'])
def register_view(request):
    name = request.data.get('name')
    email = request.data.get('email')
    password = request.data.get('password')
    role = request.data.get('role', 'patient')

    if role == 'patient':
        if Patient.objects.filter(email=email).exists():
            return Response({'error': 'Email already registered'}, status=status.HTTP_400_BAD_REQUEST)
        user = Patient.objects.create(name=name, email=email, password=password)
        token = generate_jwt(user.patient_id, 'patient')
        return Response({'token': token, 'role': 'patient', 'user_id': user.patient_id})

    elif role == 'doctor':
        if Doctor.objects.filter(email=email).exists():
            return Response({'error': 'Email already registered'}, status=status.HTTP_400_BAD_REQUEST)
        user = Doctor.objects.create(name=name, email=email, password=password)
        token = generate_jwt(user.doctor_id, 'doctor')
        return Response({'token': token, 'role': 'doctor', 'user_id': user.doctor_id})

    elif role == 'admin':
        if Admin.objects.filter(email=email).exists():
            return Response({'error': 'Email already registered'}, status=status.HTTP_400_BAD_REQUEST)
        username = email.split('@')[0]
        if Admin.objects.filter(username=username).exists():
            import random
            username = f"{username}{random.randint(100, 999)}"
        user = Admin.objects.create(username=username, email=email, password=password)
        token = generate_jwt(user.admin_id, 'admin')
        return Response({'token': token, 'role': 'admin', 'user_id': user.admin_id})
    else:
        return Response({'error': 'Invalid role'}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def profile_view(request):
    role = request.user.role
    if request.method == 'GET':
        if role == 'patient':
            serializer = PatientSerializer(request.user)
        elif role == 'doctor':
            serializer = DoctorSerializer(request.user)
        else:
            serializer = AdminSerializer(request.user)
        return Response(serializer.data)
    elif request.method in ('PUT', 'PATCH'):
        user = request.user
        data = request.data
        if role == 'patient':
            if 'name' in data: user.name = data['name']
            if 'phone' in data: user.phone = data['phone']
            if 'age' in data: user.age = data['age']
            if 'address' in data: user.address = data['address']
            if 'gender' in data: user.gender = data['gender']
            user.save()
            return Response(PatientSerializer(user).data)
        elif role == 'doctor':
            if 'name' in data: user.name = data['name']
            if 'phone' in data: user.phone = data['phone']
            if 'hospital' in data: user.hospital = data['hospital']
            if 'qualification' in data: user.qualification = data['qualification']
            if 'experience' in data: user.experience = data['experience']
            if 'fees' in data: user.fees = data['fees']
            if 'availability_mode' in data: user.availability_mode = data['availability_mode']
            if 'available_days' in data: user.available_days = data['available_days']
            if 'available_time' in data: user.available_time = data['available_time']
            # Handle specialization with auto-department mapping
            if 'specialization' in data:
                user.specialization = data['specialization']
                dept_name = SPECIALIZATION_TO_DEPARTMENT.get(data['specialization'])
                if dept_name:
                    dept = Department.objects.filter(department_name=dept_name).first()
                    if dept:
                        user.department = dept
            user.save()
            return Response(DoctorSerializer(user).data)
        else:
            if 'username' in data: user.username = data['username']
            user.save()
            return Response(AdminSerializer(user).data)

@api_view(['GET'])
@permission_classes([AllowAny])
def doctors_list(request):
    doctors = Doctor.objects.all()
    search = request.query_params.get('search')
    dept = request.query_params.get('department')
    specialization = request.query_params.get('specialization')
    availability = request.query_params.get('availability')
    if search:
        doctors = doctors.filter(
            models.Q(name__icontains=search) | models.Q(specialization__icontains=search)
        )
    if dept and dept != 'Specialization' and dept != 'All':
        doctors = doctors.filter(
            models.Q(department__department_name__icontains=dept) | models.Q(specialization__icontains=dept)
        )
    if specialization and specialization != 'All':
        doctors = doctors.filter(specialization=specialization)
    if availability and availability != 'All':
        doctors = doctors.filter(availability_mode=availability)
    
    serializer = DoctorSerializer(doctors, many=True)
    return Response(serializer.data)

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def appointments_view(request):
    if request.method == 'POST':
        if request.user.role != 'patient':
            return Response({'error': 'Only patients can book'}, status=status.HTTP_403_FORBIDDEN)
        
        doctor_id = request.data.get('doctor_id')
        date = request.data.get('date')
        time = request.data.get('time')
        reason = request.data.get('reason', '')
        
        appt = Appointment.objects.create(
            patient=request.user,
            doctor_id=doctor_id,
            appointment_date=date,
            appointment_time=time,
            reason=reason,
            status='Pending'
        )
        return Response(AppointmentSerializer(appt).data, status=status.HTTP_201_CREATED)
    
    # GET
    if request.user.role == 'patient':
        appts = Appointment.objects.filter(patient=request.user).order_by('appointment_date', 'appointment_time')
    elif request.user.role == 'doctor':
        appts = Appointment.objects.filter(doctor=request.user).order_by('appointment_date', 'appointment_time')
    else:
        appts = Appointment.objects.all().order_by('-appointment_id')
        
    serializer = AppointmentSerializer(appts, many=True)
    return Response(serializer.data)

@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def appointment_status(request, pk):
    try:
        appt = Appointment.objects.get(pk=pk)
    except Appointment.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
        
    new_status = request.data.get('status')
    if new_status in dict(Appointment.STATUS_CHOICES):
        appt.status = new_status
        appt.save()
        return Response(AppointmentSerializer(appt).data)
    return Response({'error': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_stats(request):
    role = request.user.role
    stats = {}
    today = datetime.date.today()
    if role == 'patient':
        appts = Appointment.objects.filter(patient=request.user)
        stats['upcoming'] = appts.filter(status='Approved', appointment_date__gte=today).count()
        stats['pending'] = appts.filter(status='Pending').count()
        stats['completed'] = appts.filter(status='Completed').count()
        stats['doctors_seen'] = appts.filter(status='Completed').values('doctor_id').distinct().count()
        
        # Next appointment string
        next_appt = appts.filter(status='Approved', appointment_date__gte=today).order_by('appointment_date', 'appointment_time').first()
        if next_appt:
            if next_appt.appointment_date == today:
                stats['next_appt_str'] = f"Today {next_appt.appointment_time}"
            else:
                stats['next_appt_str'] = f"{next_appt.appointment_date.strftime('%b %d')} {next_appt.appointment_time}"
        else:
            stats['next_appt_str'] = "No upcoming appointments"
            
    elif role == 'doctor':
        appts = Appointment.objects.filter(doctor=request.user)
        stats['today_appts'] = appts.filter(appointment_date=today).count()
        stats['total_patients'] = appts.values('patient_id').distinct().count()
        stats['pending_approvals'] = appts.filter(status='Pending').count()
        avg = Review.objects.filter(doctor=request.user).aggregate(Avg('rating'))['rating__avg']
        stats['rating'] = round(avg, 1) if avg else 0.0
        stats['review_count'] = Review.objects.filter(doctor=request.user).count()
        
    elif role == 'admin':
        stats['today_appts'] = Appointment.objects.filter(appointment_date=today).count()
        stats['total_doctors'] = Doctor.objects.count()
        stats['total_patients'] = Patient.objects.count()
        stats['total_appointments'] = Appointment.objects.count()
        stats['pending_approvals'] = Appointment.objects.filter(status='Pending').count()
        
        # 7-day chart data
        chart_data = []
        for i in range(6, -1, -1):
            d = today - datetime.timedelta(days=i)
            c = Appointment.objects.filter(appointment_date=d).count()
            chart_data.append(c)
        stats['chart_data'] = chart_data
        
    # Notifications
    stats['notifications'] = Notification.objects.filter(user_type=role.capitalize(), user_id=request.user.pk, is_read=False).count()
    return Response(stats)

@api_view(['GET'])
def departments_view(request):
    departments = Department.objects.all()
    serializer = DepartmentSerializer(departments, many=True)
    return Response(serializer.data)

@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsAdminUser])
def doctor_status(request, pk):
    try:
        doctor = Doctor.objects.get(pk=pk)
    except Doctor.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
        
    new_status = request.data.get('status')
    if new_status in ['Active', 'Suspended']:
        doctor.status = new_status
        doctor.save()
        return Response({'message': 'Status updated'})
    return Response({'error': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
def patients_list(request):
    patients = Patient.objects.all()
    serializer = PatientSerializer(patients, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def specializations_view(request):
    return Response({
        'specializations': [s[0] for s in SPECIALIZATION_CHOICES],
        'availability_modes': [a[0] for a in AVAILABILITY_CHOICES],
    })

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def conversations_view(request):
    role = request.user.role
    if request.method == 'GET':
        if role == 'patient':
            queryset = Conversation.objects.filter(patient=request.user)
        elif role == 'doctor':
            queryset = Conversation.objects.filter(doctor=request.user)
        else: # admin
            queryset = Conversation.objects.all()

        search = request.query_params.get('search', '').strip()
        appointment_id = request.query_params.get('appointment_id', None)

        if appointment_id:
            queryset = queryset.filter(appointment_id=appointment_id)

        if search:
            queryset = queryset.filter(
                models.Q(patient__name__icontains=search) |
                models.Q(doctor__name__icontains=search) |
                models.Q(appointment__appointment_id__icontains=search)
            )

        queryset = queryset.order_by('-updated_at')
        serializer = ConversationSerializer(queryset, many=True, context={'request': request})
        return Response(serializer.data)

    elif request.method == 'POST':
        if role == 'admin':
            return Response({'error': 'Admins cannot create conversations'}, status=status.HTTP_403_FORBIDDEN)

        appointment_id = request.data.get('appointment_id')
        if not appointment_id:
            return Response({'error': 'appointment_id required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            appt = Appointment.objects.get(pk=appointment_id)
        except Appointment.DoesNotExist:
            return Response({'error': 'Appointment not found'}, status=status.HTTP_404_NOT_FOUND)

        # Validate participation
        if role == 'patient' and appt.patient_id != request.user.patient_id:
            return Response({'error': 'Unauthorized for this appointment'}, status=status.HTTP_403_FORBIDDEN)
        if role == 'doctor' and appt.doctor_id != request.user.doctor_id:
            return Response({'error': 'Unauthorized for this appointment'}, status=status.HTTP_403_FORBIDDEN)

        conv, created = Conversation.objects.get_or_create(
            appointment=appt,
            defaults={'patient': appt.patient, 'doctor': appt.doctor}
        )
        serializer = ConversationSerializer(conv, context={'request': request})
        return Response(serializer.data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def conversation_messages(request, pk):
    role = request.user.role
    try:
        conv = Conversation.objects.get(pk=pk)
    except Conversation.DoesNotExist:
        return Response({'error': 'Conversation not found'}, status=status.HTTP_404_NOT_FOUND)

    # Permission check
    if role == 'patient' and conv.patient_id != request.user.patient_id:
        return Response({'error': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
    elif role == 'doctor' and conv.doctor_id != request.user.doctor_id:
        return Response({'error': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'GET':
        # Mark unread messages as read for recipient
        if role == 'patient':
            conv.messages.filter(sender_type='doctor', is_read=False).update(is_read=True)
        elif role == 'doctor':
            conv.messages.filter(sender_type='patient', is_read=False).update(is_read=True)

        messages = conv.messages.order_by('timestamp')
        serializer = MessageSerializer(messages, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        if role == 'admin':
            return Response({'error': 'Administrators cannot participate in conversations.'}, status=status.HTTP_403_FORBIDDEN)

        content = request.data.get('content', '').strip()
        if not content:
            return Response({'error': 'Message content cannot be empty.'}, status=status.HTTP_400_BAD_REQUEST)

        sender_id = request.user.patient_id if role == 'patient' else request.user.doctor_id
        msg = Message.objects.create(
            conversation=conv,
            sender_type=role,
            sender_id=sender_id,
            content=content
        )
        conv.save() # Update updated_at timestamp
        serializer = MessageSerializer(msg)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


import random

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def digital_prescriptions_view(request):
    if request.method == 'GET':
        appointment_id = request.query_params.get('appointment')
        doctor_id = request.query_params.get('doctor')
        
        queryset = DigitalPrescription.objects.all().order_by('-created_at')
        if appointment_id:
            queryset = queryset.filter(appointment_id=appointment_id)
        if doctor_id:
            queryset = queryset.filter(doctor_id=doctor_id)

        if request.user.role == 'doctor':
            queryset = queryset.filter(doctor_id=request.user.doctor_id)
        elif request.user.role == 'patient':
            queryset = queryset.filter(patient_id=request.user.patient_id, status='Published')

        serializer = DigitalPrescriptionSerializer(queryset, many=True, context={'request': request})
        return Response(serializer.data)

    elif request.method == 'POST':
        if request.user.role != 'doctor':
            return Response({'error': 'Only doctors can create prescriptions.'}, status=status.HTTP_403_FORBIDDEN)

        appointment_id = request.data.get('appointment_id')
        if not appointment_id:
            return Response({'error': 'appointment_id is required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            appt = Appointment.objects.get(pk=appointment_id)
        except Appointment.DoesNotExist:
            return Response({'error': 'Appointment not found.'}, status=status.HTTP_404_NOT_FOUND)

        if appt.doctor_id != request.user.doctor_id:
            return Response({'error': 'You are not assigned to this appointment.'}, status=status.HTTP_403_FORBIDDEN)

        status_val = request.data.get('status', 'Draft')
        notes = request.data.get('notes', '')
        signature_data = request.data.get('signature_data', '')
        medicines_data = request.data.get('medicines', [])

        prescription = DigitalPrescription.objects.filter(appointment=appt).first()
        if prescription:
            if prescription.status == 'Published':
                return Response({'error': 'Published prescriptions are locked against editing.'}, status=status.HTTP_400_BAD_REQUEST)
            prescription.status = status_val
            prescription.notes = notes
            prescription.signature_data = signature_data
            prescription.save()
        else:
            rx_number = f"RX-{datetime.datetime.now().year}-{random.randint(1000, 9999)}"
            prescription = DigitalPrescription.objects.create(
                rx_number=rx_number,
                appointment=appt,
                doctor=appt.doctor,
                patient=appt.patient,
                status=status_val,
                notes=notes,
                signature_data=signature_data
            )

        prescription.medicines.all().delete()
        for med in medicines_data:
            if med.get('medicine_name'):
                DigitalPrescriptionMedicine.objects.create(
                    prescription=prescription,
                    medicine_name=med.get('medicine_name', ''),
                    dosage=med.get('dosage', ''),
                    frequency=med.get('frequency', ''),
                    duration=med.get('duration', ''),
                    instructions=med.get('instructions', '')
                )

        serializer = DigitalPrescriptionSerializer(prescription, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK if prescription else status.HTTP_201_CREATED)


@api_view(['GET', 'PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def digital_prescription_detail_view(request, pk):
    try:
        prescription = DigitalPrescription.objects.get(pk=pk)
    except DigitalPrescription.DoesNotExist:
        return Response({'error': 'Prescription not found.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        if request.user.role == 'doctor' and prescription.doctor_id != request.user.doctor_id:
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
        if request.user.role == 'patient' and (prescription.patient_id != request.user.patient_id or prescription.status != 'Published'):
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

        serializer = DigitalPrescriptionSerializer(prescription, context={'request': request})
        return Response(serializer.data)

    elif request.method in ['PUT', 'PATCH']:
        if request.user.role != 'doctor' or prescription.doctor_id != request.user.doctor_id:
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

        if prescription.status == 'Published':
            return Response({'error': 'Published prescriptions cannot be modified.'}, status=status.HTTP_400_BAD_REQUEST)

        status_val = request.data.get('status', prescription.status)
        notes = request.data.get('notes', prescription.notes)
        signature_data = request.data.get('signature_data', prescription.signature_data)
        medicines_data = request.data.get('medicines', [])

        prescription.status = status_val
        prescription.notes = notes
        prescription.signature_data = signature_data
        prescription.save()

        if 'medicines' in request.data:
            prescription.medicines.all().delete()
            for med in medicines_data:
                if med.get('medicine_name'):
                    DigitalPrescriptionMedicine.objects.create(
                        prescription=prescription,
                        medicine_name=med.get('medicine_name', ''),
                        dosage=med.get('dosage', ''),
                        frequency=med.get('frequency', ''),
                        duration=med.get('duration', ''),
                        instructions=med.get('instructions', '')
                    )

        serializer = DigitalPrescriptionSerializer(prescription, context={'request': request})
        return Response(serializer.data)


@api_view(['GET', 'POST', 'PUT'])
@permission_classes([IsAuthenticated])
def vitals_view(request):
    role = getattr(request.user, 'role', None)
    if role != 'patient':
        return Response({'error': 'Only patients can access health vitals.'}, status=status.HTTP_403_FORBIDDEN)

    patient = request.user
    vitals, created = PatientVitals.objects.get_or_create(patient=patient)

    if request.method == 'GET':
        serializer = PatientVitalsSerializer(vitals)
        return Response(serializer.data)

    elif request.method in ['POST', 'PUT']:
        vitals.blood_pressure = request.data.get('blood_pressure', vitals.blood_pressure)
        vitals.pulse = request.data.get('pulse', vitals.pulse)
        vitals.blood_sugar = request.data.get('blood_sugar', vitals.blood_sugar)
        vitals.temperature = request.data.get('temperature', vitals.temperature)
        vitals.weight = request.data.get('weight', vitals.weight)
        vitals.spo2 = request.data.get('spo2', vitals.spo2)
        vitals.save()
        serializer = PatientVitalsSerializer(vitals)
        return Response(serializer.data)


def build_password_reset_email(user_name, reset_url):
    greeting = f"Hello {user_name}," if user_name else "Hello Valued User,"
    html_content = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Reset Your Password - DocXCare</title>
  <style>
    body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f7fc; margin: 0; padding: 0; color: #1e293b; }}
    .email-container {{ max-width: 580px; margin: 30px auto; background: #ffffff; border-radius: 16px; overflow: hidden; box-shadow: 0 10px 30px rgba(0,0,0,0.08); border: 1px solid #e2e8f0; }}
    .email-header {{ background: linear-gradient(135deg, #0f172a, #1e293b); padding: 32px 24px; text-align: center; }}
    .logo-box {{ display: inline-flex; align-items: center; gap: 8px; font-size: 24px; font-weight: 800; color: #ffffff; letter-spacing: -0.5px; }}
    .brand-x {{ color: #2a6bff; }}
    .email-body {{ padding: 36px 32px; background-color: #ffffff; }}
    .greeting {{ font-size: 18px; font-weight: 700; color: #0f172a; margin-bottom: 12px; }}
    .heading {{ font-size: 22px; font-weight: 800; color: #2a6bff; margin-top: 0; margin-bottom: 16px; }}
    .text-content {{ font-size: 15px; line-height: 1.6; color: #475569; margin-bottom: 24px; }}
    .btn-wrapper {{ text-align: center; margin: 32px 0; }}
    .btn-reset {{ display: inline-block; padding: 14px 32px; background: linear-gradient(135deg, #2a6bff, #6f8fff); color: #ffffff !important; text-decoration: none; font-weight: 700; font-size: 15px; border-radius: 30px; box-shadow: 0 6px 18px rgba(42,107,255,0.35); }}
    .url-box {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 10px; padding: 14px; font-size: 12px; color: #64748b; word-break: break-all; margin-top: 20px; }}
    .notice-box {{ background: #fff8e6; border-left: 4px solid #f59e0b; padding: 14px 16px; border-radius: 6px; font-size: 13px; color: #78350f; margin-top: 24px; }}
    .email-footer {{ background-color: #f8fafc; border-top: 1px solid #e2e8f0; padding: 24px; text-align: center; font-size: 12px; color: #94a3b8; }}
  </style>
</head>
<body>
  <div class="email-container">
    <div class="email-header">
      <div class="logo-box">
        <span>Doc<span class="brand-x">X</span>Care</span>
      </div>
      <div style="color: #94a3b8; font-size: 12px; margin-top: 4px; text-transform: uppercase; letter-spacing: 1px;">Unified Healthcare Portal</div>
    </div>
    <div class="email-body">
      <div class="greeting">{greeting}</div>
      <h2 class="heading">Password Reset Request</h2>
      <p class="text-content">We received a request to reset your password for your DocXCare account. Click the button below to set up a new password:</p>

      <div class="btn-wrapper">
        <a href="{reset_url}" class="btn-reset" target="_blank">Reset Password</a>
      </div>

      <p class="text-content" style="font-size: 13px; color: #64748b;">If the button above does not work, copy and paste the following link into your browser:</p>
      <div class="url-box"><a href="{reset_url}" style="color: #2a6bff;">{reset_url}</a></div>

      <div class="notice-box">
        <strong>⏰ Expiration Notice:</strong> This password reset link is time-limited and will expire in 24 hours.
      </div>

      <p class="text-content" style="margin-top: 24px; font-size: 13px;"><strong>Security Notice:</strong> If you did not request a password reset, you can safely ignore this email. Your password will remain unchanged and your account stays secure.</p>
    </div>
    <div class="email-footer">
      &copy; 2026 DocXCare Medical Portal. All rights reserved.<br>
      This is an automated security email. Please do not reply directly to this message.
    </div>
  </div>
</body>
</html>"""
    return html_content


@api_view(['POST'])
@permission_classes([AllowAny])
def password_reset_request_view(request):
    email = request.data.get('email', '').strip()
    if not email:
        return Response({'error': 'Please enter your registered email address.'}, status=status.HTTP_400_BAD_REQUEST)

    user = None
    role = None

    patient = Patient.objects.filter(email=email).first()
    if patient:
        user = patient
        role = 'patient'
        user_id = patient.patient_id
        user_name = patient.name
    else:
        doctor = Doctor.objects.filter(email=email).first()
        if doctor:
            user = doctor
            role = 'doctor'
            user_id = doctor.doctor_id
            user_name = doctor.name
        else:
            admin = Admin.objects.filter(email=email).first()
            if admin:
                user = admin
                role = 'admin'
                user_id = admin.admin_id
                user_name = admin.username

    if not user:
        return Response({'error': 'Email address not found in DocXCare records.'}, status=status.HTTP_404_NOT_FOUND)

    # Create or update existing pending password reset request in database
    existing_req = PasswordResetRequest.objects.filter(email=email, status='Pending').first()
    if existing_req:
        reset_req = existing_req
    else:
        reset_req = PasswordResetRequest.objects.create(
            user_type=role,
            user_id=user_id,
            user_name=user_name,
            email=email,
            status='Pending'
        )

    # Log Notification audit record
    Notification.objects.create(
        user_type='Admin',
        user_id=1,
        message=f"Password Reset Request submitted by {user_name} ({email})"
    )

    serializer = PasswordResetRequestSerializer(reset_req)
    return Response({
        'message': 'Password reset request submitted successfully. DocXCare Administration will review your request and issue a temporary password.',
        'data': serializer.data
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def admin_password_reset_requests_list(request):
    if getattr(request.user, 'role', None) != 'admin':
        return Response({'error': 'Administrator access required.'}, status=status.HTTP_403_FORBIDDEN)

    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()

    requests_qs = PasswordResetRequest.objects.all().order_by('-created_at')

    if status_filter:
        requests_qs = requests_qs.filter(status=status_filter)

    if query:
        requests_qs = requests_qs.filter(
            models.Q(user_name__icontains=query) | models.Q(email__icontains=query)
        )

    serializer = PasswordResetRequestSerializer(requests_qs, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def admin_password_reset_action(request, pk):
    if getattr(request.user, 'role', None) != 'admin':
        return Response({'error': 'Administrator access required.'}, status=status.HTTP_403_FORBIDDEN)

    reset_req = PasswordResetRequest.objects.filter(request_id=pk).first()
    if not reset_req:
        return Response({'error': 'Reset request not found.'}, status=status.HTTP_404_NOT_FOUND)

    action = request.data.get('action') # 'approve' or 'reject'
    if action not in ['approve', 'reject']:
        return Response({'error': 'Invalid action. Choose approve or reject.'}, status=status.HTTP_400_BAD_REQUEST)

    if action == 'approve':
        alphabet = string.ascii_letters + string.digits
        temp_pwd = 'DxC' + ''.join(secrets.choice(alphabet) for _ in range(7))

        # Update user's actual password in database
        role = reset_req.user_type
        user_id = reset_req.user_id

        if role == 'patient':
            Patient.objects.filter(patient_id=user_id).update(password=temp_pwd)
        elif role == 'doctor':
            Doctor.objects.filter(doctor_id=user_id).update(password=temp_pwd)
        elif role == 'admin':
            Admin.objects.filter(admin_id=user_id).update(password=temp_pwd)

        reset_req.temp_password = temp_pwd
        reset_req.requires_password_change = True
        reset_req.status = 'Approved'
        reset_req.save()

        Notification.objects.create(
            user_type=role.capitalize(),
            user_id=user_id,
            message=f"Your Password Reset Request has been approved. Temporary password: {temp_pwd}"
        )

        serializer = PasswordResetRequestSerializer(reset_req)
        return Response({
            'message': 'Password reset request approved. Temporary password generated.',
            'temp_password': temp_pwd,
            'data': serializer.data
        }, status=status.HTTP_200_OK)

    elif action == 'reject':
        reset_req.status = 'Rejected'
        reset_req.requires_password_change = False
        reset_req.save()

        serializer = PasswordResetRequestSerializer(reset_req)
        return Response({
            'message': 'Password reset request rejected.',
            'data': serializer.data
        }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def force_password_change_view(request):
    new_password = request.data.get('new_password', '').strip()
    if not new_password or len(new_password) < 6:
        return Response({'error': 'Password must be at least 6 characters long.'}, status=status.HTTP_400_BAD_REQUEST)

    user = request.user
    role = getattr(user, 'role', 'patient')
    user_id = getattr(user, f"{role}_id", None) or user.pk

    # Update user's permanent password
    user.password = new_password
    user.save()

    # Complete any approved reset requests for this user
    email = getattr(user, 'email', '')
    PasswordResetRequest.objects.filter(email=email, status='Approved').update(
        status='Completed',
        requires_password_change=False,
        temp_password=None
    )

    Notification.objects.create(
        user_type=role.capitalize(),
        user_id=user_id,
        message="Your temporary password was successfully updated to your new permanent password."
    )

    return Response({
        'message': 'Password changed successfully. You now have full access to your portal.'
    }, status=status.HTTP_200_OK)



