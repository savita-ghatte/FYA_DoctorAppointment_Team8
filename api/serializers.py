from rest_framework import serializers
from .models import Patient, Doctor, Admin, Department, Appointment, Prescription, Review, Notification, Conversation, Message, DigitalPrescription, DigitalPrescriptionMedicine, PatientVitals, PasswordResetRequest

class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = ['patient_id', 'name', 'age', 'gender', 'email', 'phone', 'address']

class PatientVitalsSerializer(serializers.ModelSerializer):
    class Meta:
        model = PatientVitals
        fields = ['vitals_id', 'patient', 'blood_pressure', 'pulse', 'blood_sugar', 'temperature', 'weight', 'spo2', 'updated_at']

class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = '__all__'

from django.db.models import Avg
class DoctorSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source='department.department_name', read_only=True)
    rating = serializers.SerializerMethodField()
    patient_count = serializers.SerializerMethodField()
    review_count = serializers.SerializerMethodField()

    class Meta:
        model = Doctor
        fields = ['doctor_id', 'department', 'department_name', 'name', 'qualification', 'specialization', 'experience', 'hospital', 'fees', 'availability_mode', 'available_days', 'available_time', 'email', 'phone', 'rating', 'review_count', 'status', 'patient_count']
        

    def get_patient_count(self, obj):
        return Appointment.objects.filter(doctor=obj).values('patient_id').distinct().count()

    def get_rating(self, obj):
        avg = Review.objects.filter(doctor=obj).aggregate(Avg('rating'))['rating__avg']
        return round(avg, 1) if avg else 0.0

    def get_review_count(self, obj):
        return Review.objects.filter(doctor=obj).count()

class AdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = Admin
        fields = ['admin_id', 'username', 'email']

class AppointmentSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.name', read_only=True)
    patient_phone = serializers.CharField(source='patient.phone', read_only=True)
    doctor_name = serializers.CharField(source='doctor.name', read_only=True)
    department_name = serializers.CharField(source='doctor.department.department_name', read_only=True)
    hospital = serializers.CharField(source='doctor.hospital', read_only=True)
    doctor_specialization = serializers.CharField(source='doctor.specialization', read_only=True)
    doctor_experience = serializers.IntegerField(source='doctor.experience', read_only=True)
    doctor_fees = serializers.DecimalField(source='doctor.fees', max_digits=10, decimal_places=2, read_only=True)
    doctor_availability_mode = serializers.CharField(source='doctor.availability_mode', read_only=True)
    
    class Meta:
        model = Appointment
        fields = '__all__'

class PrescriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Prescription
        fields = '__all__'

class MessageSerializer(serializers.ModelSerializer):
    formatted_time = serializers.SerializerMethodField()

    class Meta:
        model = Message
        fields = ['message_id', 'conversation', 'sender_type', 'sender_id', 'content', 'is_read', 'timestamp', 'formatted_time']

    def get_formatted_time(self, obj):
        if not obj.timestamp:
            return ""
        return obj.timestamp.strftime("%b %d, %I:%M %p")

class ConversationSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.name', read_only=True)
    patient_email = serializers.CharField(source='patient.email', read_only=True)
    doctor_name = serializers.CharField(source='doctor.name', read_only=True)
    doctor_specialization = serializers.CharField(source='doctor.specialization', read_only=True)
    appointment_date = serializers.DateField(source='appointment.appointment_date', read_only=True)
    appointment_time = serializers.TimeField(source='appointment.appointment_time', read_only=True)
    appointment_status = serializers.CharField(source='appointment.status', read_only=True)
    appointment_reason = serializers.CharField(source='appointment.reason', read_only=True)
    last_message = serializers.SerializerMethodField()
    last_message_time = serializers.SerializerMethodField()
    unread_count = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = [
            'conversation_id', 'appointment', 'patient', 'doctor',
            'patient_name', 'patient_email', 'doctor_name', 'doctor_specialization',
            'appointment_date', 'appointment_time', 'appointment_status', 'appointment_reason',
            'last_message', 'last_message_time', 'unread_count',
            'created_at', 'updated_at'
        ]

    def get_last_message(self, obj):
        msg = obj.messages.order_by('-timestamp').first()
        return msg.content if msg else ""

    def get_last_message_time(self, obj):
        msg = obj.messages.order_by('-timestamp').first()
        return msg.timestamp.strftime("%b %d, %I:%M %p") if msg and msg.timestamp else ""

    def get_unread_count(self, obj):
        request = self.context.get('request')
        if not request or not hasattr(request, 'user'):
            return 0
        role = getattr(request.user, 'role', None)
        if role == 'patient':
            return obj.messages.filter(sender_type='doctor', is_read=False).count()
        elif role == 'doctor':
            return obj.messages.filter(sender_type='patient', is_read=False).count()
        return 0


class DigitalPrescriptionMedicineSerializer(serializers.ModelSerializer):
    class Meta:
        model = DigitalPrescriptionMedicine
        fields = ['medicine_id', 'medicine_name', 'dosage', 'frequency', 'duration', 'instructions']


class DigitalPrescriptionSerializer(serializers.ModelSerializer):
    medicines = DigitalPrescriptionMedicineSerializer(many=True, read_only=True)
    doctor_name = serializers.CharField(source='doctor.name', read_only=True)
    doctor_specialization = serializers.CharField(source='doctor.specialization', read_only=True)
    doctor_qualification = serializers.CharField(source='doctor.qualification', read_only=True)
    doctor_hospital = serializers.CharField(source='doctor.hospital', read_only=True)
    patient_name = serializers.CharField(source='patient.name', read_only=True)
    patient_age = serializers.IntegerField(source='patient.age', read_only=True)
    patient_gender = serializers.CharField(source='patient.gender', read_only=True)
    patient_email = serializers.CharField(source='patient.email', read_only=True)
    appointment_date = serializers.DateField(source='appointment.appointment_date', read_only=True)
    appointment_time = serializers.TimeField(source='appointment.appointment_time', read_only=True)
    appointment_reason = serializers.CharField(source='appointment.reason', read_only=True)
    formatted_date = serializers.SerializerMethodField()

    class Meta:
        model = DigitalPrescription
        fields = [
            'prescription_id', 'rx_number', 'appointment', 'doctor', 'patient',
            'status', 'notes', 'signature_data', 'created_at', 'updated_at',
            'formatted_date', 'doctor_name', 'doctor_specialization', 'doctor_qualification',
            'doctor_hospital', 'patient_name', 'patient_age', 'patient_gender',
            'patient_email', 'appointment_date', 'appointment_time', 'appointment_reason',
            'medicines'
        ]

    def get_formatted_date(self, obj):
        return obj.created_at.strftime("%B %d, %Y - %I:%M %p") if obj.created_at else ""


class PasswordResetRequestSerializer(serializers.ModelSerializer):
    formatted_date = serializers.SerializerMethodField()

    class Meta:
        model = PasswordResetRequest
        fields = [
            'request_id', 'user_type', 'user_id', 'user_name', 'email',
            'status', 'temp_password', 'requires_password_change',
            'created_at', 'updated_at', 'formatted_date'
        ]

    def get_formatted_date(self, obj):
        return obj.created_at.strftime("%B %d, %Y - %I:%M %p") if obj.created_at else ""



