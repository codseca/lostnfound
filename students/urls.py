from django.urls import path
from . import views

urlpatterns = [
	# Public student management (no database)
	path('', views.student_list, name='student_list'),
	path('add/', views.student_add, name='student_add'),
	path('<int:sid>/edit/', views.student_edit, name='student_edit'),
	path('<int:sid>/delete/', views.student_delete, name='student_delete'),
	
	# Student verification
	path('verify/', views.verify_student, name='verify_student'),
	
	# Admin student management
	path('admin/', views.admin_student_list, name='admin_student_list'),
	path('admin/add/', views.admin_add_student, name='admin_add_student'),
	path('admin/<int:sid>/edit/', views.admin_edit_student, name='admin_edit_student'),
]
