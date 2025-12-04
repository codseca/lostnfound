from django.shortcuts import render, redirect
from django.http import Http404
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages

# In-memory storage for Exercise 15
students = [
	{"id": 1, "name": "Alice Johnson", "roll": "2303 7176 23 331 026", "details": "CSE Third Year", "email": "alice.johnson@cit.edu", "verified": True},
	{"id": 2, "name": "Bob Smith", "roll": "2303 7176 23 331 027", "details": "CSE Third Year", "email": "bob.smith@cit.edu", "verified": True},
	{"id": 3, "name": "Charlie Brown", "roll": "2303 7176 23 331 028", "details": "CSE Third Year", "email": "charlie.brown@cit.edu", "verified": True},
	{"id": 4, "name": "Diana Prince", "roll": "2303 7176 22 331 015", "details": "CSE Second Year", "email": "diana.prince@cit.edu", "verified": True},
	{"id": 5, "name": "Eve Wilson", "roll": "2303 7176 24 331 035", "details": "CSE Fourth Year", "email": "eve.wilson@cit.edu", "verified": False},
]


def student_list(request):
	return render(request, 'students/student_list.html', {"students": students})


def student_add(request):
	if request.method == 'POST':
		name = request.POST.get('name', '').strip()
		roll = request.POST.get('roll', '').strip()
		details = request.POST.get('details', '').strip()
		if not name or not roll:
			return render(request, 'students/student_add.html', {"error": "Name and Roll are required."})
		new_id = (max([s["id"] for s in students]) + 1) if students else 1
		students.append({"id": new_id, "name": name, "roll": roll, "details": details})
		return redirect('student_list')
	return render(request, 'students/student_add.html')


def student_edit(request, sid: int):
	student = next((s for s in students if s["id"] == sid), None)
	if not student:
		raise Http404('Student not found')
	if request.method == 'POST':
		name = request.POST.get('name', '').strip()
		roll = request.POST.get('roll', '').strip()
		details = request.POST.get('details', '').strip()
		if not name or not roll:
			return render(request, 'students/student_edit.html', {"student": student, "error": "Name and Roll are required."})
		student.update({"name": name, "roll": roll, "details": details})
		return redirect('student_list')
	return render(request, 'students/student_edit.html', {"student": student})


def student_delete(request, sid: int):
	global students
	students = [s for s in students if s["id"] != sid]
	return redirect('student_list')


# Student verification system
def verify_student(request):
	if request.method == 'POST':
		roll_number = request.POST.get('roll_number', '').strip()
		email = request.POST.get('email', '').strip()
		
		if not roll_number or not email:
			return render(request, 'students/verify_student.html', {"error": "Roll number and email are required."})
		
		# Check if student exists and is verified
		student = next((s for s in students if s['roll'] == roll_number and s['email'] == email), None)
		
		if not student:
			return render(request, 'students/verify_student.html', {"error": "Student not found. Please check your roll number and email."})
		
		if not student.get('verified', False):
			return render(request, 'students/verify_student.html', {"error": "Your student account is not verified yet. Please contact admin."})
		
		# Student is verified, show success
		return render(request, 'students/verify_success.html', {"student": student})
	
	return render(request, 'students/verify_student.html')


# Admin functions for student management
def is_admin(user):
	return user.is_superuser

@user_passes_test(is_admin)
def admin_student_list(request):
	return render(request, 'students/admin_student_list.html', {"students": students})

@user_passes_test(is_admin)
def admin_add_student(request):
	if request.method == 'POST':
		name = request.POST.get('name', '').strip()
		roll = request.POST.get('roll', '').strip()
		details = request.POST.get('details', '').strip()
		email = request.POST.get('email', '').strip()
		
		if not name or not roll or not email:
			return render(request, 'students/admin_add_student.html', {"error": "Name, Roll, and Email are required."})
		
		# Check if student already exists
		if any(s['roll'] == roll for s in students):
			return render(request, 'students/admin_add_student.html', {"error": "Student with this roll number already exists."})
		
		new_id = (max([s["id"] for s in students]) + 1) if students else 1
		students.append({"id": new_id, "name": name, "roll": roll, "details": details, "email": email})
		messages.success(request, f'Student {name} added successfully!')
		return redirect('admin_student_list')
	
	return render(request, 'students/admin_add_student.html')

@user_passes_test(is_admin)
def admin_edit_student(request, sid: int):
	student = next((s for s in students if s["id"] == sid), None)
	if not student:
		raise Http404('Student not found')
	
	if request.method == 'POST':
		name = request.POST.get('name', '').strip()
		roll = request.POST.get('roll', '').strip()
		details = request.POST.get('details', '').strip()
		email = request.POST.get('email', '').strip()
		
		if not name or not roll or not email:
			return render(request, 'students/admin_edit_student.html', {"student": student, "error": "Name, Roll, and Email are required."})
		
		# Check if roll number is taken by another student
		if any(s['roll'] == roll and s['id'] != sid for s in students):
			return render(request, 'students/admin_edit_student.html', {"student": student, "error": "Roll number already taken by another student."})
		
		student.update({"name": name, "roll": roll, "details": details, "email": email})
		messages.success(request, f'Student {name} updated successfully!')
		return redirect('admin_student_list')
	
	return render(request, 'students/admin_edit_student.html', {"student": student})
