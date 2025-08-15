
from django.contrib import admin
from django.urls import path,include
from Hospital_app import views # Import views from the same directory
from django.conf import settings
from django.conf.urls.static import static
from pathlib import Path


urlpatterns = [
    path('admin/', admin.site.urls),
    
    path('', views.universal_login, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    path('logout/',views.admin_logout, name='admin_logout'),
    path('logout_employee/',views.logout_employee, name='logout_employee'),
    path('change_password/',views.change_password, name='change_password'), 
    path('add_designation/', views.add_designation, name='add-designation'),
    path('designation_list/', views.designation_list, name='designation-list'),
    path('delete_designation/<int:designation_id>/', views.delete_designation, name='delete-designation'),
    path('edit_designation/<int:designation_id>/', views.edit_designation, name='edit-designation'),
    
    path('create_employee/',views.create_employee, name='create_employee'),
    path('employee_list/',views.employee_list, name='employee_list'),
    
    path('edit_employee/<int:employee_id>/', views.edit_employee, name='edit_employee'),
    
    path('employee/delete/<int:employee_id>/',views.delete_employee, name='delete_employee'),
    path('update_status_false/<int:user_id>/', views.update_status_false, name='update_status_false'),
    path('update_status_true/<int:user_id>/', views.update_status_true, name='update_status_true'),
    
    path('add_patient/', views.add_patient, name='add_patient'),
    path('patients/', views.patient_list, name='patient_list'),
    path('patients/<int:pk>/', views.patient_detail, name='patient_detail'),
    
    
    path('patient_evaluation_form/<int:patient_id>/', views.patient_evaluation_form, name='patient_evaluation_form'),
    path('patient_report_view/', views.patient_report_view, name='patient_report_view'),
    
    path('patient_reports/', views.patient_reports, name='patient_reports'),
    path('patient_report_slip/<pk>/', views.patient_report_slip, name='patient_report_slip'), 
      
    path('update-payment/<int:patient_id>/', views.update_payment, name='update_payment'),
    path('update-report-payment/<int:report_id>/', views.update_report_payment, name='update_report_payment'),
     
]