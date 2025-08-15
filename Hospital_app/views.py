from django.shortcuts import render

# Create your views here.

from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from .models import Employee,Patient


# Create your views here.
def dashboard(request):
    total_patients = Patient.objects.count()
    total_employees = Employee.objects.count()

    context = {
        'patients_count': total_patients,  # Just total patients
        'employee_count': total_employees,
    }
   
    return render(request,'dashboard.html',context)

def universal_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)

        if user is not None:
            if user.is_superuser:
                login(request, user)
                return redirect('dashboard')
            else:
                try:
                    employee = Employee.objects.get(user=user)
                    if employee.status:  # Check if employee status is True (active)
                        login(request, user)
                        return redirect('dashboard')  # Redirect to dashboard on successful login
                    else:
                        return render(request, 'admin_login.html', {'error': "Your account is inactive. Please contact administration."})
                except Employee.DoesNotExist:
                    return render(request, 'admin_login.html', {'error': "Invalid username or password."})
        else:
            return render(request, 'admin_login.html', {'error': "Invalid username or password."})

    return render(request, 'admin_login.html')



@login_required
def admin_logout(request):
    logout(request)
    return redirect('login')

from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from .models import Employee,Designation
from django.contrib.auth.hashers import make_password
from django.contrib import messages


@login_required
def add_designation(request):
    if request.method == 'POST':
        name = request.POST.get('designation_name').strip()
        
        # Back-end validation for numeric check
        if name.isnumeric():
            messages.error(request, 'Designation name cannot be numeric.')
            return redirect('add-designation')
        
        # Back-end validation for duplicate check
        if Designation.objects.filter(name=name).exists():
            messages.error(request, 'Designation name already exists.')
            return redirect('add-designation')
        
        # If validation passes, save the new designation
        designation = Designation.objects.create(name=name)
        designation.save()
        messages.success(request, 'Designation added successfully.')
        return redirect('add-designation')
    
    # Fetch existing designations for front-end validation
    designations = list(Designation.objects.values_list('name', flat=True))
    return render(request, 'add_designation.html', {'designations': designations})


from django.shortcuts import render
from .models import Designation
@login_required
def designation_list(request):
    designations = Designation.objects.all()
    return render(request, 'designation_list.html', {'designations': designations})
# views.py

from django.shortcuts import render, redirect, get_object_or_404
from .models import Designation
@login_required
def delete_designation(request, designation_id):
    designation = get_object_or_404(Designation, id=designation_id)
    designation.delete()
    return redirect('designation-list')

# views.py

# views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages  # Import messages
from .models import Designation
@login_required
def edit_designation(request, designation_id):
    designation = get_object_or_404(Designation, id=designation_id)
    
    if request.method == 'POST':
        name = request.POST['designation_name']
        designation.name = name
        designation.save()
        
        # Add success message
        messages.success(request, 'Designation updated successfully.')
        
        return redirect('designation-list')
    
    return render(request, 'edit_designation.html', {'designation': designation})


@login_required
def logout_employee(request):
    logout(request)
    return redirect('login') 

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.models import User
from django.db import IntegrityError
from .models import Employee, Designation
from django.contrib.auth.decorators import login_required

@login_required
def create_employee(request):
    designations = Designation.objects.all()

    if request.method == 'POST':
        name = request.POST['name']
        email = request.POST['email']
        phone = request.POST['phone']
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')
        profile_image = request.FILES.get('profile_image')
        gender = request.POST['gender']
        dob = request.POST['dob']
        date_of_joining = request.POST['date_of_joining']
        designation_id = request.POST['designation']
        address = request.POST['address']
        bank_name = request.POST['bank_name']
        account_number = request.POST['account_number']
        pan_number = request.POST['pan_number']
        status = request.POST.get('status', True)
        employee_type = request.POST['type']

        if employee_type == 'user':
            username = request.POST['username']
            if password != confirm_password:
                messages.error(request, "Passwords do not match")
                return render(request, 'create_employee.html', {'designations': designations})

            if User.objects.filter(username=username).exists():
                messages.error(request, "Username already exists")
                return render(request, 'create_employee.html', {'designations': designations})

            if User.objects.filter(email=email).exists():
                messages.error(request, "Email already exists")
                return render(request, 'create_employee.html', {'designations': designations})

            user = User(username=username, email=email)
            user.set_password(password)
        else:
            base_username = email.split('@')[0]
            username = base_username
            counter = 1
            while User.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1

            user = User(username=username, email=email)
            user.set_unusable_password()

        try:
            user.save()
        except IntegrityError:
            messages.error(request, "There was an error saving the user. Please try again.")
            return render(request, 'create_employee.html', {'designations': designations})

        designation = Designation.objects.get(id=designation_id)

        try:
            employee = Employee(
                user=user,
                name=name,
                phone=phone,
                profile_image=profile_image,
                gender=gender,
                dob=dob,
                date_of_joining=date_of_joining,
                designation=designation,
                address=address,
                bank_name=bank_name,
                account_number=account_number,
                pan_number=pan_number,
                status=status,
                type=employee_type
            )
            employee.save()
        except IntegrityError as e:
            user.delete()
            error_message = str(e)
            messages.error(request, f"There was an error saving the employee: {error_message}")
            return render(request, 'create_employee.html', {'designations': designations})

        if employee_type == 'user':
            messages.success(request, "User created successfully")
        else:
            messages.success(request, "Employee created successfully")

        return redirect('create_employee')

    return render(request, 'create_employee.html', {'designations': designations})


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.models import User
from .models import Employee, Designation
from django.contrib.auth.decorators import login_required

@login_required
def edit_employee(request, employee_id):
    employee = get_object_or_404(Employee, id=employee_id)
    designations = Designation.objects.all()

    if request.method == 'POST':
        name = request.POST['name']
        email = request.POST['email']
        phone = request.POST['phone']
        profile_image = request.FILES.get('profile_image')
        gender = request.POST['gender']
        dob = request.POST['dob']
        date_of_joining = request.POST['date_of_joining']
        designation_id = request.POST['designation']
        address = request.POST['address']
        bank_name = request.POST['bank_name']
        account_number = request.POST['account_number']
        pan_number = request.POST['pan_number']
        # Preserve the original status
        status = employee.status

        if User.objects.filter(email=email).exclude(id=employee.user.id).exists():
            messages.error(request, "Email already exists")
            return render(request, 'edit_employee.html', {'employee': employee, 'designations': designations})

        employee.user.email = email
        employee.user.save()

        employee.name = name
        employee.phone = phone
        if profile_image:
            employee.profile_image = profile_image
        employee.gender = gender
        employee.dob = dob
        employee.date_of_joining = date_of_joining
        employee.designation = Designation.objects.get(id=designation_id)
        employee.address = address
        employee.bank_name = bank_name
        employee.account_number = account_number
        employee.pan_number = pan_number
        employee.status = status
        employee.save()

        messages.success(request, "Employee updated successfully")
        return redirect('employee_list')

    return render(request, 'edit_employee.html', {'employee': employee, 'designations': designations})




# from django.contrib.auth import authenticate, login
# from django.shortcuts import render, redirect
# from django.contrib.auth.models import User
# from .models import employee

# def login_employee(request):
#     if request.method == 'POST':
#         username = request.POST['username']
#         password = request.POST['password']
#         user = authenticate(request, username=username, password=password)

#         if user is not None:
#             # Check if the user is a superuser (admin)
#             if user.is_superuser:
#                 return render(request, 'employee_login.html', {'error': "Invalid username or password."})

#             employee = employee.objects.get(user=user)  # Assuming OneToOneField between employee and User
#             if employee.status:  # Check if employee status is True (active)
#                 login(request, user)
#                 return redirect('dashboard')  # Redirect to dashboard on successful login
#             else:
#                 return render(request, 'employee_login.html', {'error': "Your account is inactive. Please contact administration."})
#         else:
#             return render(request, 'employee_login.html', {'error': "Invalid username or password."})

#     return render(request, 'employee_login.html')




@login_required
def logout_employee(request):
    logout(request)
    return redirect('login') 


from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash, authenticate
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import HttpResponseForbidden

@login_required
def change_password(request):
    if request.method == 'POST':
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if current_password and new_password and confirm_password:
            # Check if the current password is correct
            user = authenticate(username=request.user.username, password=current_password)
            if user is not None:
                if new_password == confirm_password:
                    # Update the password
                    request.user.set_password(new_password)
                    request.user.save()
                    update_session_auth_hash(request, request.user)  # Important!
                    messages.success(request, 'Your password has been successfully updated!')
                    return redirect('change_password')
                else:
                    messages.error(request, 'New passwords do not match.')
            else:
                messages.error(request, 'Current password is incorrect.')
        else:
            messages.error(request, 'Please fill out all fields.')
    
    return render(request, 'change_password.html')





# views.py
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Employee

@login_required
def employee_list(request):
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    employees = Employee.objects.all()
    
    if start_date and end_date:
        employees = employees.filter(date_of_joining__range=[start_date, end_date])
    
    return render(request, 'employee_list.html', {'employees': employees})

@login_required
def delete_employee(request, employee_id):
    employee = get_object_or_404(Employee, id=employee_id)
    if request.method == 'POST':
        employee.user.delete()
        return redirect('employee_list')
    return render(request, 'delete_employee.html', {'employee': employee})

from django.contrib.auth import logout

def update_status_false(request, user_id):
    user_profile = get_object_or_404(Employee, pk=user_id)
    
    user_profile.status = False
    user_profile.save()
    
    # Force logout if the user is currently logged in
    if request.user == user_profile.user:
        logout(request)
    
    return redirect('employee_list')


def update_status_true(request, user_id):
    user_profile = get_object_or_404(Employee, pk=user_id)
    
    user_profile.status = True
    user_profile.save()
    return redirect('employee_list') 


#add patient

from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib.auth.decorators import login_required
import logging
from datetime import datetime
# from .models import Block, Category, Subcategory, Patient, Bed

logger = logging.getLogger(__name__)



from django.shortcuts import render, redirect
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from .models import Patient

from django.utils import timezone
from .models import Patient
import random

from django.shortcuts import render, redirect
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from .models import Patient

@login_required
def add_patient(request):
    error = None

    if request.method == 'POST':
        patient_name = request.POST.get('patient_name')
        patient_age = request.POST.get('patient_age')
        patient_sex = request.POST.get('patient_sex')
        contact_no = request.POST.get('contact_no')
        diagnosis = request.POST.get('diagnosis')
        chief_complaint = request.POST.get('chief_complaint')

        # Get new address fields
        at = request.POST.get('at')
        po = request.POST.get('po')
        ps = request.POST.get('ps')
        dist = request.POST.get('dist')
        pin = request.POST.get('pin')

        mode_of_payment = request.POST.get('mode_of_payment')
        price = request.POST.get('price')
        transaction_id = request.POST.get('transaction_id', '').strip() or None

        try:
            price = float(price) if price else 50
        except ValueError:
            price = 50

        if not patient_name:
            error = "Patient name is required."

        # Validate mobile number length (max 10 digits)
        if contact_no and len(contact_no) > 10:
            error = "Mobile number cannot exceed 10 digits."

        if mode_of_payment == 'Bank' and not transaction_id:
            error = "Transaction ID is required for online payment."

        if not error:
            patient = Patient(
                patient_name=patient_name,
                patient_age=int(patient_age) if patient_age else None,
                patient_sex=patient_sex,
                contact_no=contact_no,
                diagnosis=diagnosis,
                chief_complaint=chief_complaint,
                at=at,
                po=po,
                ps=ps,
                dist=dist,
                pin=pin,
                registration_date=timezone.now().date(),
                price=price,
                mode_of_payment=mode_of_payment,
                transaction_id=transaction_id,
                online_amount=price if mode_of_payment == 'Bank' else None,
                cash_amount=price if mode_of_payment == 'Cash' else None,
            )
            patient.save()
            return redirect('add_patient')

    context = {
        'error': error,
        'default_price': 50,
        'default_date': timezone.now().date(),
    }
    return render(request, 'patient_registration.html', context)





#patient list
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Patient

@login_required
def patient_list(request):
    patients = Patient.objects.all().order_by('-registration_date')
    return render(request, 'view_patient_registration.html', {'patients': patients})

@login_required
def patient_detail(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    return render(request, 'patient_prescription.html', {'patient': patient})



#patient prescription

from django.shortcuts import render, get_object_or_404
from .models import Patient  # adjust import to your app structure
@login_required
def patient_evaluation_form(request, patient_id):
    patient = get_object_or_404(Patient, id=patient_id)
    return render(request, 'patient_prescription.html', {'patient': patient})





# views.py
from django.shortcuts import render, redirect
from .models import Patient, PatientReport
from django.utils import timezone
@login_required
def patient_report_view(request):
    error = None
    patient = None
    show_report_form = False
    serial_number = ""  

    def get_next_serial_number():
        last_report = PatientReport.objects.order_by('-id').first()
        if last_report and last_report.serial_number.isdigit():
            next_serial = int(last_report.serial_number) + 1
        else:
            next_serial = 1
        return f"{next_serial:02d}"

    if request.method == "POST":
        if 'regd_no_submit' in request.POST:
            regd_no = request.POST.get('regd_no').strip()
            try:
                patient = Patient.objects.get(registration_number=regd_no)
                show_report_form = True
                serial_number = get_next_serial_number()  
            except Patient.DoesNotExist:
                error = f"No patient found with registration number {regd_no}"

        elif 'report_submit' in request.POST:
            regd_no = request.POST.get('regd_no').strip()
            try:
                patient = Patient.objects.get(registration_number=regd_no)
                show_report_form = True
            except Patient.DoesNotExist:
                error = "Patient not found."
                return render(request, 'patient_treatment_report.html', {
                    'error': error,
                    'show_report_form': False
                })

            serial_number = request.POST.get('serial_number')
            no_of_treatments = int(request.POST.get('no_of_treatments', 1))
            token_number = request.POST.get('token_number')
            mode_of_payment = request.POST.get('mode_of_payment')
            transaction_id = request.POST.get('transaction_id')

            total = no_of_treatments * 60

            report = PatientReport(
                patient=patient,
                no_of_treatments=no_of_treatments,
                token_number=token_number,
                serial_number=serial_number,
                total=total,
                mode_of_payment=mode_of_payment,
                transaction_id=transaction_id if mode_of_payment == 'Bank' else None,
                report_date=timezone.now(),
            )
            report.save()
            return redirect('patient_report_view')

    else:
        serial_number = get_next_serial_number()

    context = {
        'error': error,
        'patient': patient,
        'show_report_form': show_report_form,
        'serial_number': serial_number,
    }

    return render(request, 'patient_treatment_report.html', context)



#report table
from django.shortcuts import render
from .models import PatientReport
@login_required
def patient_reports(request):
    reports = PatientReport.objects.all()
    return render(request, 'Treatment_report_table.html', {'reports': reports})


# views.py
from .models import PatientReport, Patient
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from num2words import num2words

@login_required
def patient_report_slip(request, pk):
    report = PatientReport.objects.get(pk=pk)
    patient = report.patient  # Related patient via ForeignKey

    # ✅ Convert total to words (if total exists)
    total_in_words = ''
    if report.total:
        total_in_words = num2words(report.total, to='cardinal', lang='en').capitalize() + ' only'

    context = {
        'report': report,
        'patient': patient,

        # Token & Report Info
        'token_number': report.token_number,
        'serial_number': report.serial_number,
        'report_date': report.created_at,

        # Financial Info
        'amount': report.total,
        'total': report.total,
        'total_in_words': total_in_words,

        # Patient Info (from report and patient)
        'patient_name': report.patient_name,
        'patient_age': report.patient_age,
        'patient_sex': report.patient_sex,
        'registration_number': patient.registration_number,
        'patient_registration_date': patient.registration_date,

        # Address & Contact
        'at': report.at,
        'po': report.po,
        'ps': report.ps,
        'dist': report.dist,
        'pin': report.pin,
        'contact_no': report.contact_no,
    }

    return render(request, 'patient_report_invoice.html', context)


# views.py
from django.shortcuts import redirect, get_object_or_404
from .models import Patient  # replace with your actual model

@login_required
def update_payment(request, patient_id):
    if request.method == 'POST':
        patient = get_object_or_404(Patient, id=patient_id)
        new_mode = request.POST.get('mode_of_payment')
        if new_mode in ['Cash', 'Bank']:  # optional validation
            patient.mode_of_payment = new_mode
            patient.save()
    return redirect(request.META.get('HTTP_REFERER', 'some_default_view'))


from django.shortcuts import get_object_or_404, redirect
from .models import PatientReport  # Use your actual model name

@login_required
def update_report_payment(request, report_id):
    if request.method == 'POST':
        report = get_object_or_404(PatientReport, id=report_id)
        new_mode = request.POST.get('mode_of_payment')
        if new_mode in ['Cash', 'Bank']:  # Only allow valid options
            report.mode_of_payment = new_mode
            report.save()
    return redirect(request.META.get('HTTP_REFERER', '/'))
