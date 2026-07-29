from django.db import models

# Specialization choices for doctors
SPECIALIZATION_CHOICES = [
    ('Cardiologist', 'Cardiologist'),
    ('Neurologist', 'Neurologist'),
    ('Orthopedic Surgeon', 'Orthopedic Surgeon'),
    ('Dermatologist', 'Dermatologist'),
    ('Pediatrician', 'Pediatrician'),
    ('ENT Specialist', 'ENT Specialist'),
    ('Gynecologist', 'Gynecologist'),
    ('General Physician', 'General Physician'),
]

# Maps specialization to department name for auto-assignment
SPECIALIZATION_TO_DEPARTMENT = {
    'Cardiologist': 'Cardiology',
    'Neurologist': 'Neurology',
    'Orthopedic Surgeon': 'Orthopedics',
    'Dermatologist': 'Dermatology',
    'Pediatrician': 'Pediatrics',
    'ENT Specialist': 'ENT',
    'Gynecologist': 'Gynecology',
}

AVAILABILITY_CHOICES = [
    ('Online', 'Online'),
    ('Offline', 'Offline'),
    ('Both', 'Both'),
]

class Department(models.Model):
    department_id = models.AutoField(primary_key=True, db_column='Department_ID')
    department_name = models.CharField(max_length=100, unique=True, db_column='Department_Name')
    description = models.TextField(blank=True, null=True, db_column='Description')

    class Meta:
        managed = False
        db_table = 'Departments'

    def __str__(self):
        return self.department_name

class Patient(models.Model):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]
    patient_id = models.AutoField(primary_key=True, db_column='Patient_ID')
    name = models.CharField(max_length=100, db_column='Name')
    age = models.IntegerField(blank=True, null=True, db_column='Age')
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True, null=True, db_column='Gender')
    email = models.CharField(max_length=100, unique=True, db_column='Email')
    phone = models.CharField(max_length=15, blank=True, null=True, db_column='Phone')
    address = models.TextField(blank=True, null=True, db_column='Address')
    password = models.CharField(max_length=255, db_column='Password')

    class Meta:
        managed = False
        db_table = 'Patients'

    def __str__(self):
        return self.name

class Doctor(models.Model):
    doctor_id = models.AutoField(primary_key=True, db_column='Doctor_ID')
    department = models.ForeignKey(Department, models.DO_NOTHING, db_column='Department_ID', blank=True, null=True)
    name = models.CharField(max_length=100, db_column='Name')
    qualification = models.CharField(max_length=100, blank=True, null=True, db_column='Qualification')
    specialization = models.CharField(max_length=100, choices=SPECIALIZATION_CHOICES, blank=True, null=True, db_column='Specialization')
    experience = models.IntegerField(blank=True, null=True, db_column='Experience')
    hospital = models.CharField(max_length=100, blank=True, null=True, db_column='Hospital')
    fees = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, db_column='Fees')
    availability_mode = models.CharField(max_length=20, choices=AVAILABILITY_CHOICES, default='Both', blank=True, null=True, db_column='Availability_Mode')
    available_days = models.CharField(max_length=100, blank=True, null=True, db_column='Available_Days')
    available_time = models.CharField(max_length=100, blank=True, null=True, db_column='Available_Time')
    email = models.CharField(max_length=100, unique=True, blank=True, null=True, db_column='Email')
    phone = models.CharField(max_length=15, blank=True, null=True, db_column='Phone')
    password = models.CharField(max_length=255, blank=True, null=True, db_column='Password')
    status = models.CharField(max_length=20, default='Active', db_column='Status')

    class Meta:
        managed = False
        db_table = 'Doctors'

    def __str__(self):
        return self.name

class Appointment(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    ]
    appointment_id = models.AutoField(primary_key=True, db_column='Appointment_ID')
    patient = models.ForeignKey(Patient, models.DO_NOTHING, db_column='Patient_ID')
    doctor = models.ForeignKey(Doctor, models.DO_NOTHING, db_column='Doctor_ID')
    appointment_date = models.DateField(blank=True, null=True, db_column='Appointment_Date')
    appointment_time = models.TimeField(blank=True, null=True, db_column='Appointment_Time')
    reason = models.TextField(blank=True, null=True, db_column='Reason')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, blank=True, null=True, db_column='Status')

    class Meta:
        managed = False
        db_table = 'Appointments'

class Prescription(models.Model):
    prescription_id = models.AutoField(primary_key=True, db_column='Prescription_ID')
    appointment = models.ForeignKey(Appointment, models.DO_NOTHING, db_column='Appointment_ID')
    diagnosis = models.TextField(blank=True, null=True, db_column='Diagnosis')
    medicine = models.CharField(max_length=255, blank=True, null=True, db_column='Medicine')
    dosage = models.CharField(max_length=100, blank=True, null=True, db_column='Dosage')
    instructions = models.TextField(blank=True, null=True, db_column='Instructions')

    class Meta:
        managed = False
        db_table = 'Prescriptions'

class Admin(models.Model):
    admin_id = models.AutoField(primary_key=True, db_column='Admin_ID')
    username = models.CharField(unique=True, max_length=50, db_column='Username')
    email = models.CharField(unique=True, max_length=100, blank=True, null=True, db_column='Email')
    password = models.CharField(max_length=255, db_column='Password')

    class Meta:
        managed = False
        db_table = 'Admins'

    def __str__(self):
        return self.username

class Review(models.Model):
    review_id = models.AutoField(primary_key=True, db_column='Review_ID')
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, db_column='Patient_ID')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, db_column='Doctor_ID')
    rating = models.IntegerField(db_column='Rating')
    comment = models.TextField(blank=True, null=True, db_column='Comment')
    created_at = models.DateTimeField(auto_now_add=True, db_column='Created_At')

    class Meta:
        db_table = 'Reviews'

class Notification(models.Model):
    notification_id = models.AutoField(primary_key=True, db_column='Notification_ID')
    user_type = models.CharField(max_length=20, db_column='User_Type')  # 'Admin', 'Doctor', 'Patient'
    user_id = models.IntegerField(db_column='User_ID')
    message = models.TextField(db_column='Message')
    is_read = models.BooleanField(default=False, db_column='Is_Read')
    created_at = models.DateTimeField(auto_now_add=True, db_column='Created_At')

    class Meta:
        db_table = 'Notifications'

class Conversation(models.Model):
    conversation_id = models.AutoField(primary_key=True, db_column='Conversation_ID')
    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE, db_column='Appointment_ID', related_name='conversation')
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, db_column='Patient_ID')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, db_column='Doctor_ID')
    created_at = models.DateTimeField(auto_now_add=True, db_column='Created_At')
    updated_at = models.DateTimeField(auto_now=True, db_column='Updated_At')

    class Meta:
        db_table = 'Conversations'

class Message(models.Model):
    message_id = models.AutoField(primary_key=True, db_column='Message_ID')
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, db_column='Conversation_ID', related_name='messages')
    sender_type = models.CharField(max_length=20, db_column='Sender_Type')  # 'patient' or 'doctor'
    sender_id = models.IntegerField(db_column='Sender_ID')
    content = models.TextField(db_column='Content')
    is_read = models.BooleanField(default=False, db_column='Is_Read')
    timestamp = models.DateTimeField(auto_now_add=True, db_column='Timestamp')

    class Meta:
        db_table = 'Messages'


class DigitalPrescription(models.Model):
    STATUS_CHOICES = [
        ('Draft', 'Draft'),
        ('Published', 'Published'),
    ]
    prescription_id = models.AutoField(primary_key=True, db_column='Prescription_ID')
    rx_number = models.CharField(max_length=50, unique=True, db_column='RX_Number')
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE, db_column='Appointment_ID', related_name='digital_prescriptions')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, db_column='Doctor_ID')
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, db_column='Patient_ID')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Draft', db_column='Status')
    notes = models.TextField(blank=True, null=True, db_column='Notes')
    signature_data = models.TextField(blank=True, null=True, db_column='Signature_Data')
    created_at = models.DateTimeField(auto_now_add=True, db_column='Created_At')
    updated_at = models.DateTimeField(auto_now=True, db_column='Updated_At')

    class Meta:
        db_table = 'DigitalPrescriptions'

    def __str__(self):
        return f"{self.rx_number} - {self.doctor.name} for {self.patient.name}"


class DigitalPrescriptionMedicine(models.Model):
    medicine_id = models.AutoField(primary_key=True, db_column='Medicine_ID')
    prescription = models.ForeignKey(DigitalPrescription, on_delete=models.CASCADE, db_column='Prescription_ID', related_name='medicines')
    medicine_name = models.CharField(max_length=255, db_column='Medicine_Name')
    dosage = models.CharField(max_length=100, db_column='Dosage')
    frequency = models.CharField(max_length=100, db_column='Frequency')
    duration = models.CharField(max_length=100, db_column='Duration')
    instructions = models.CharField(max_length=255, blank=True, null=True, db_column='Instructions')

    class Meta:
        db_table = 'DigitalPrescriptionMedicines'

    def __str__(self):
        return f"{self.medicine_name} ({self.dosage})"


class PatientVitals(models.Model):
    vitals_id = models.AutoField(primary_key=True, db_column='Vitals_ID')
    patient = models.OneToOneField(Patient, on_delete=models.CASCADE, db_column='Patient_ID', related_name='vitals')
    blood_pressure = models.CharField(max_length=50, default='120/80', db_column='Blood_Pressure')
    pulse = models.IntegerField(default=72, db_column='Pulse')
    blood_sugar = models.IntegerField(default=98, db_column='Blood_Sugar')
    temperature = models.DecimalField(max_digits=5, decimal_places=1, default=98.6, db_column='Temperature')
    weight = models.DecimalField(max_digits=5, decimal_places=1, default=68.5, db_column='Weight')
    spo2 = models.IntegerField(default=99, db_column='SpO2')
    updated_at = models.DateTimeField(auto_now=True, db_column='Updated_At')

    class Meta:
        db_table = 'PatientVitals'

    def __str__(self):
        return f"Vitals for {self.patient.name}"


class PasswordResetRequest(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
        ('Completed', 'Completed'),
    ]
    request_id = models.AutoField(primary_key=True, db_column='Request_ID')
    user_type = models.CharField(max_length=20, db_column='User_Type')
    user_id = models.IntegerField(db_column='User_ID')
    user_name = models.CharField(max_length=100, db_column='User_Name')
    email = models.CharField(max_length=100, db_column='Email')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending', db_column='Status')
    temp_password = models.CharField(max_length=100, blank=True, null=True, db_column='Temp_Password')
    requires_password_change = models.BooleanField(default=False, db_column='Requires_Password_Change')
    created_at = models.DateTimeField(auto_now_add=True, db_column='Created_At')
    updated_at = models.DateTimeField(auto_now=True, db_column='Updated_At')

    class Meta:
        db_table = 'PasswordResetRequests'

    def __str__(self):
        return f"Reset Request #{self.request_id} - {self.email} ({self.status})"




