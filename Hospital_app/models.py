from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import User
import random


# Create your models here.
class Designation(models.Model):
    name = models.CharField(max_length=100)

class Employee(models.Model):
    USER = 'user'
    EMPLOYEE = 'employee'

    TYPE_CHOICES = [
        (USER, 'User'),
        (EMPLOYEE, 'Employee'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=10,null=True)
    employee_id = models.CharField(max_length=10, unique=True, null=True)
    phone = models.CharField(max_length=15, blank=True, null=True)
    profile_image = models.ImageField(upload_to='profile_images/', blank=True, null=True)
    gender = models.CharField(max_length=10, null=True)
    dob = models.DateField(null=True)
    date_of_joining = models.DateField(null=True)
    designation = models.ForeignKey(Designation, on_delete=models.CASCADE, null=True)
    address = models.TextField(null=True)
    bank_name = models.CharField(max_length=100, null=True)
    account_number = models.CharField(max_length=50, null=True)
    pan_number = models.CharField(max_length=10, null=True)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES, default=USER)
    
    ACTIVE = 'active'
    INACTIVE = 'inactive'

    STATUS_CHOICES = [
        (True, 'Active'),
        (False, 'Inactive'),
    ]

    status = models.BooleanField(choices=STATUS_CHOICES, default=True, null=True, blank=True)

    def __str__(self):
        return self.user.username

    def save(self, *args, **kwargs):
        if not self.employee_id:
            self.employee_id = self.generate_unique_employee_id()
        super().save(*args, **kwargs)

    def generate_unique_employee_id(self):
        employee_id = ''.join(random.choices('0123456789', k=10))
        while Employee.objects.filter(employee_id=employee_id).exists():
            employee_id = ''.join(random.choices('0123456789', k=10))
        return employee_id
    
    
import random
from django.db import models
from django.utils import timezone

class Patient(models.Model):
    registration_number = models.BigIntegerField(unique=True, blank=True, null=True)
    patient_name = models.CharField(max_length=100, null=True, blank=True)
    patient_age = models.PositiveIntegerField(null=True, blank=True)
    patient_sex = models.CharField(max_length=10, null=True, blank=True)
    contact_no = models.CharField(max_length=15, null=True, blank=True)
    diagnosis = models.CharField(max_length=255, null=True, blank=True)
    chief_complaint = models.CharField(max_length=255, null=True, blank=True)

    # 🛠️ Replace address field with individual address parts
    at = models.CharField(max_length=100, null=True, blank=True)
    po = models.CharField(max_length=100, null=True, blank=True)
    ps = models.CharField(max_length=100, null=True, blank=True)
    dist = models.CharField(max_length=100, null=True, blank=True)
    pin = models.CharField(max_length=10, null=True, blank=True)

    price = models.DecimalField(max_digits=10, decimal_places=2, default=50)
    mode_of_payment = models.CharField(max_length=20, null=True, blank=True)
    registration_date = models.DateField(default=timezone.now)

    transaction_id = models.CharField(max_length=100, null=True, blank=True)
    online_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    cash_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.registration_number:
            while True:
                reg_num = random.randint(1000000000, 9999999999)  # 10-digit number
                if not Patient.objects.filter(registration_number=reg_num).exists():
                    self.registration_number = reg_num
                    break
        super().save(*args, **kwargs)

    def __str__(self):
        return self.patient_name or 'Unnamed Patient'



from django.db import models
from django.utils import timezone
from .models import Patient  # or wherever your Patient model is defined

class PatientReport(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='reports')

    # Snapshot fields copied from Patient
    patient_name = models.CharField(max_length=100, null=True, blank=True)
    patient_age = models.PositiveIntegerField(null=True, blank=True)
    patient_sex = models.CharField(max_length=10, null=True, blank=True)
    contact_no = models.CharField(max_length=15, null=True, blank=True)
    at = models.CharField(max_length=100, null=True, blank=True)
    po = models.CharField(max_length=100, null=True, blank=True)
    ps = models.CharField(max_length=100, null=True, blank=True)
    dist = models.CharField(max_length=100, null=True, blank=True)
    pin = models.CharField(max_length=10, null=True, blank=True)

    # Report-specific fields
    no_of_treatments = models.PositiveIntegerField(default=1)
    token_number = models.CharField(max_length=50, null=True, blank=True)
    report_date = models.DateField(default=timezone.now)
    serial_number = models.CharField(max_length=50, null=True, blank=True)

    total = models.DecimalField(max_digits=10, decimal_places=2, default=60)
    total_in_words = models.CharField(max_length=255, null=True, blank=True)

    mode_of_payment = models.CharField(
        max_length=20,
        null=True,
        blank=True,
        choices=[
            ('Cash', 'Cash'),
            ('Bank', 'Bank'),
        ]
    )
    transaction_id = models.CharField(max_length=100, null=True, blank=True)
    online_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    cash_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Report for {self.patient_name or self.patient}"

    def save(self, *args, **kwargs):
        # Copy patient data on save if not already populated
        if self.patient:
            self.patient_name = self.patient.patient_name
            self.patient_age = self.patient.patient_age
            self.patient_sex = self.patient.patient_sex
            self.contact_no = self.patient.contact_no
            self.at = self.patient.at
            self.po = self.patient.po
            self.ps = self.patient.ps
            self.dist = self.patient.dist
            self.pin = self.patient.pin
            # Use patient's price if available
            price_per_treatment = float(self.patient.price or 60)
            self.total = self.no_of_treatments * price_per_treatment

        super().save(*args, **kwargs)
