# from django.shortcuts import render, redirect

# items = []  # simulate DB

# def item_list(request):
#     return render(request, 'lostfound/item_list.html', {'items': items})

# def add_item(request):
#     if request.method == 'POST':
#         new_item = {
#             'id': len(items) + 1,
#             'name': request.POST['name'],
#             'description': request.POST['description'],
#             'status': request.POST['status'],
#             'contact': request.POST['contact']
#         }
#         items.append(new_item)
#         return redirect('item_list')
#     return render(request, 'lostfound/add_item.html')

# def delete_item(request, item_id):
#     global items
#     items = [i for i in items if i['id'] != item_id]
#     return redirect('item_list')
# from django.shortcuts import render, redirect
# from django.contrib.auth.forms import UserCreationForm
# from django.contrib.auth import login

# def signup(request):
#     if request.method == 'POST':
#         form = UserCreationForm(request.POST)
#         if form.is_valid():
#             user = form.save()
#             login(request, user)  # auto-login after signup
#             return redirect('item_list')
#     else:
#         form = UserCreationForm()
#     return render(request, 'registration/signup.html', {'form': form})
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login
from django.http import HttpResponseForbidden
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from .models import Item
from .forms import ItemForm


def _render_welcome(request, extra_context=None):
    """Render the welcome page with the admin login form."""
    admin_form = AuthenticationForm(request=request)
    admin_form.fields["username"].widget.attrs.update(
        {"class": "form-control", "placeholder": "Admin username"}
    )
    admin_form.fields["password"].widget.attrs.update(
        {"class": "form-control", "placeholder": "Admin password"}
    )
    context = {"admin_form": admin_form}
    if extra_context:
        context.update(extra_context)
    return render(request, "welcome.html", context)


# Home page: list all items with search and filtering
def item_list(request):
    search_query = request.GET.get('search', '')
    category_filter = request.GET.get('category', '')
    status_filter = request.GET.get('status', '')
    
    items = Item.objects.all()
    
    # Apply filters
    if search_query:
        items = items.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(unique_features__icontains=search_query)
        )
    
    if category_filter:
        items = items.filter(category=category_filter)
    
    if status_filter:
        items = items.filter(status=status_filter)
    
    items = items.order_by("-created_at")
    
    context = {
        "items": items,
        "search_query": search_query,
        "category_filter": category_filter,
        "status_filter": status_filter,
        "categories": Item.CATEGORY_CHOICES,
    }
    return render(request, "item_list.html", context)


# Student entry validation
def student_entry(request):
    if request.method == 'POST':
        student_name = request.POST.get('student_name', '').strip()
        roll_number = request.POST.get('roll_number', '').strip()
        
        if not student_name or not roll_number:
            messages.error(request, 'Please provide both name and roll number.')
            return _render_welcome(request)
        
        # Validate CIT roll number format: 2303 7176 23 331 026
        # Year (4 digits) + College Code (7176) + Branch (2 digits) + Serial (6 digits)
        import re
        roll_pattern = r'^\d{4}\s+7176\s+\d{2}\s+\d{3}\s+\d{3}$'
        
        if not re.match(roll_pattern, roll_number):
            messages.error(request, 'Invalid CIT roll number format. Please use: YYYY 7176 XX XXX XXX')
            return _render_welcome(request)
        
        # Check if student exists in our system
        from students.views import students
        student = next((s for s in students if s['roll'] == roll_number), None)
        
        if not student:
            messages.error(request, f'Student with roll number {roll_number} not found in our database.')
            return _render_welcome(request)

        if not student.get('verified', False):
            messages.error(request, 'Your student account is not verified yet. Please contact admin.')
            return _render_welcome(request)
        
        # Valid student - create session
        request.session['student_name'] = student_name
        request.session['student_roll'] = roll_number
        request.session['student_verified'] = True
        
        messages.success(request, f'Welcome, {student_name}! You are now logged in as a student.')
        return redirect('student_dashboard')
    
    return _render_welcome(request)


# Student dashboard (session-based, no Django auth required)
def student_dashboard(request):
    if not request.session.get('student_verified'):
        messages.error(request, 'Please verify your student status first.')
        return redirect('dashboard')
    
    # Get recent items
    recent_items = Item.objects.filter(admin_status='verified').order_by("-created_at")[:10]
    
    context = {
        'student_name': request.session.get('student_name'),
        'student_roll': request.session.get('student_roll'),
        'recent_items': recent_items,
    }
    return render(request, 'student_dashboard.html', context)


# Dashboard based on user role
def dashboard(request):
    if request.user.is_authenticated:
        # Regular Django user (admin)
        if request.user.is_superuser:
            # Admin dashboard
            items = Item.objects.all().order_by("-created_at")
            pending_items = Item.objects.filter(admin_status='pending').count()
            verified_items = Item.objects.filter(admin_status='verified').count()
            claimed_items = Item.objects.filter(admin_status='claimed').count()
            
            context = {
                'items': items,
                'pending_items': pending_items,
                'verified_items': verified_items,
                'claimed_items': claimed_items,
                'is_admin': True,
            }
            return render(request, 'dashboard.html', context)
        else:
            # Regular user dashboard
            user_items = Item.objects.filter(user=request.user).order_by("-created_at")
            recent_items = Item.objects.all().order_by("-created_at")[:5]
            
            context = {
                'user_items': user_items,
                'recent_items': recent_items,
                'is_admin': False,
            }
            return render(request, 'dashboard.html', context)
    else:
        # Not authenticated - show welcome page
        return _render_welcome(request)


# Signup view for new users
def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # auto login after signup
            return redirect("dashboard")
    else:
        form = UserCreationForm()
    return render(request, "registration/signup.html", {"form": form})


# Add a new lost/found item (only for logged-in users)
@login_required
def add_item(request):
    if request.method == "POST":
        form = ItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.user = request.user  # link item to the logged-in user
            
            # Auto-fill contact info if not provided
            if not item.contact_email and request.user.email:
                item.contact_email = request.user.email
            
            item.save()
            
            # Show success message with next steps
            if item.status == 'lost':
                messages.success(request, f'✅ Your lost item "{item.name}" has been reported! It will be reviewed by admin and then visible to everyone.')
            else:
                messages.success(request, f'✅ Your found item "{item.name}" has been reported! It will be reviewed by admin and then available for claiming.')
            
            return redirect("dashboard")
    else:
        form = ItemForm()
        # Pre-fill contact info if available
        if request.user.email:
            form.fields['contact_email'].initial = request.user.email
    
    return render(request, "add_item.html", {"form": form})


# Delete an item (only owner or admin can delete)
@login_required
def delete_item(request, item_id):
    item = get_object_or_404(Item, id=item_id)
    if request.user == item.user or request.user.is_superuser:
        item.delete()
        return redirect("item_list")
    else:
        return HttpResponseForbidden("You are not allowed to delete this item.")


# Admin-only views
def is_admin(user):
    return user.is_superuser

@user_passes_test(is_admin)
def admin_dashboard(request):
    items = Item.objects.all().order_by("-created_at")
    pending_items = Item.objects.filter(admin_status='pending').count()
    verified_items = Item.objects.filter(admin_status='verified').count()
    claimed_items = Item.objects.filter(admin_status='claimed').count()
    
    context = {
        'items': items,
        'pending_items': pending_items,
        'verified_items': verified_items,
        'claimed_items': claimed_items,
    }
    return render(request, 'admin_dashboard.html', context)

@user_passes_test(is_admin)
def admin_verify_item(request, item_id):
    item = get_object_or_404(Item, id=item_id)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'verify':
            item.admin_status = 'verified'
            item.verified_at = timezone.now()
            item.save()
            messages.success(request, f'Item "{item.name}" has been verified.')
        elif action == 'reject':
            item.admin_status = 'closed'
            item.save()
            messages.warning(request, f'Item "{item.name}" has been rejected.')
        return redirect('admin_dashboard')
    
    return render(request, 'admin_verify_item.html', {'item': item})

@user_passes_test(is_admin)
def admin_update_status(request, item_id):
    item = get_object_or_404(Item, id=item_id)
    if request.method == 'POST':
        new_status = request.POST.get('admin_status')
        if new_status in ['pending', 'verified', 'claimed', 'closed']:
            item.admin_status = new_status
            if new_status == 'verified' and not item.verified_at:
                item.verified_at = timezone.now()
            elif new_status == 'claimed':
                item.claimed_by = request.user
                item.claimed_at = timezone.now()
            item.save()
            messages.success(request, f'Item status updated to {new_status}.')
        return redirect('admin_dashboard')
    
    return render(request, 'admin_update_status.html', {'item': item})


# Claim item functionality
@login_required
def claim_item(request, item_id):
    item = get_object_or_404(Item, id=item_id)
    
    # Check if item can be claimed
    can_claim, reason = item.can_be_claimed_by(request.user)
    if not can_claim:
        messages.error(request, reason)
        return redirect('item_detail', item_id=item_id)
    
    if request.method == 'POST':
        confirmation = request.POST.get('confirmation')
        if confirmation == 'yes':
            item.admin_status = 'claimed'
            item.claimed_by = request.user
            item.claimed_at = timezone.now()
            item.save()
            
            # Send notification to the finder (in real app, this would be an email)
            messages.success(request, f'🎉 Congratulations! You have successfully claimed "{item.name}".')
            messages.info(request, f'📧 Contact the finder at {item.contact_email} to arrange pickup.')
            messages.warning(request, f'⚠️ Please bring valid ID when picking up the item.')
            
            return redirect('dashboard')
        else:
            return redirect('item_detail', item_id=item_id)
    
    return render(request, 'claim_item.html', {'item': item})


# Item detail view with potential matches
def item_detail(request, item_id):
    item = get_object_or_404(Item, id=item_id)
    matching_items = item.get_matching_items()
    
    context = {
        'item': item,
        'matching_items': matching_items,
    }
    return render(request, 'item_detail.html', context)


# Contact item owner
@login_required
def contact_owner(request, item_id):
    item = get_object_or_404(Item, id=item_id)
    
    # Get contact info based on user authorization
    contact_info = item.get_contact_info(request.user)
    if not contact_info:
        messages.error(request, 'Contact information is not available for this item yet.')
        return redirect('item_detail', item_id=item_id)
    
    if request.method == 'POST':
        message = request.POST.get('message', '')
        if message.strip():
            # In a real app, you'd send an email here
            messages.success(request, f'📧 Message sent to {item.user.username} about "{item.name}".')
            messages.info(request, f'📱 You can also contact them directly at {contact_info["email"]}')
            return redirect('item_detail', item_id=item_id)
        else:
            messages.error(request, 'Please enter a message.')
    
    return render(request, 'contact_owner.html', {'item': item, 'contact_info': contact_info})


# Student-specific views (session-based)
def student_add_item(request):
    if not request.session.get('student_verified'):
        messages.error(request, 'Please verify your student status first.')
        return redirect('dashboard')
    
    if request.method == "POST":
        form = ItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            # Create a temporary user for session-based students
            from django.contrib.auth.models import User
            student_user, created = User.objects.get_or_create(
                username=f"student_{request.session['student_roll']}",
                defaults={
                    'first_name': request.session['student_name'],
                    'email': f"{request.session['student_roll']}@cit.edu",
                    'is_active': True,
                    'is_staff': False,
                    'is_superuser': False
                }
            )
            item.user = student_user
            
            # Auto-fill contact info
            if not item.contact_email:
                item.contact_email = f"{request.session['student_roll']}@cit.edu"
            
            item.save()
            
            # Show success message
            if item.status == 'lost':
                messages.success(request, f'✅ Your lost item "{item.name}" has been reported! It will be reviewed by admin and then visible to everyone.')
            else:
                messages.success(request, f'✅ Your found item "{item.name}" has been reported! It will be reviewed by admin and then available for claiming.')
            
            return redirect('student_dashboard')
    else:
        form = ItemForm()
        # Pre-fill contact info
        form.fields['contact_email'].initial = f"{request.session['student_roll']}@cit.edu"
    
    return render(request, "student_add_item.html", {"form": form})


def student_item_detail(request, item_id):
    if not request.session.get('student_verified'):
        messages.error(request, 'Please verify your student status first.')
        return redirect('dashboard')
    
    item = get_object_or_404(Item, id=item_id)
    matching_items = item.get_matching_items()
    
    context = {
        'item': item,
        'matching_items': matching_items,
        'student_name': request.session.get('student_name'),
    }
    return render(request, 'student_item_detail.html', context)


def student_logout(request):
    request.session.flush()
    messages.success(request, 'You have been logged out successfully.')
    return redirect('dashboard')
