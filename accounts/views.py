from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import PasswordChangeForm
from .models import StudentProfile
from tests.models import Attempt
from django.db import models
from django.views.decorators.csrf import csrf_protect

User = get_user_model()


@csrf_protect
def register_view(request):
    """Student registration view with proper validation"""
    # Clear any old messages
    storage = messages.get_messages(request)
    storage.used = True
    
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        roll_number = request.POST.get('roll_number', '').strip()
        branch = request.POST.get('branch')
        year = request.POST.get('year')
        
        # ✅ Check if username already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken! Please choose another.")
            return render(request, 'accounts/register.html', {
                'username': username,
                'email': email,
                'roll_number': roll_number,
                'branch': branch,
                'year': year
            })
        
        # ✅ Check if email already exists
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered! Please use another email.")
            return render(request, 'accounts/register.html', {
                'username': username,
                'email': email,
                'roll_number': roll_number,
                'branch': branch,
                'year': year
            })
        
        # ✅ Check if passwords match
        if password != confirm_password:
            messages.error(request, "Passwords do not match!")
            return render(request, 'accounts/register.html', {
                'username': username,
                'email': email,
                'roll_number': roll_number,
                'branch': branch,
                'year': year
            })
        
        # ✅ Check if password is not empty
        if not password or len(password) < 4:
            messages.error(request, "Password must be at least 4 characters long!")
            return render(request, 'accounts/register.html', {
                'username': username,
                'email': email,
                'roll_number': roll_number,
                'branch': branch,
                'year': year
            })
        
        try:
            # Create user
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                is_student=True
            )
            
            # Create student profile
            StudentProfile.objects.create(
                user=user,
                roll_number=roll_number,
                branch=branch,
                year=year
            )
            
            messages.success(request, "Registration successful! Please login.")
            return redirect('login')
            
        except Exception as e:
            messages.error(request, f"Registration failed: {str(e)}")
            return render(request, 'accounts/register.html', {
                'username': username,
                'email': email,
                'roll_number': roll_number,
                'branch': branch,
                'year': year
            })
    
    return render(request, 'accounts/register.html')


@csrf_protect
def login_view(request):
    """Student/Admin login view"""
    # Clear any old messages
    storage = messages.get_messages(request)
    storage.used = True
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            
            # Redirect based on role
            if user.is_superuser or user.is_staff:
                return redirect('admin_dashboard')
            else:
                return redirect('student_dashboard')
        else:
            messages.error(request, "Invalid username or password!")
            return render(request, 'accounts/login.html')
    
    return render(request, 'accounts/login.html')


def logout_view(request):
    """Logout user"""
    storage = messages.get_messages(request)
    storage.used = True
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')


def redirect_to_dashboard(request):
    """Redirect to appropriate dashboard based on role"""
    if request.user.is_authenticated:
        if request.user.is_superuser or request.user.is_staff:
            return redirect('admin_dashboard')
        else:
            return redirect('student_dashboard')
    return redirect('login')


# ============== STUDENT PROFILE ==============
@login_required
def profile_view(request):
    """View student profile"""
    user = request.user
    student = user.student_profile
    
    # Get student's attempts
    attempts = Attempt.objects.filter(student=user)
    total_attempts = attempts.count()
    passed = attempts.filter(is_passed=True).count()
    failed = attempts.filter(is_passed=False).count()
    avg_score = attempts.aggregate(models.Avg('score_obtained'))['score_obtained__avg'] or 0
    
    context = {
        'user': user,
        'student': student,
        'total_attempts': total_attempts,
        'passed': passed,
        'failed': failed,
        'avg_score': round(avg_score, 2),
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def edit_profile(request):
    """Edit student profile"""
    user = request.user
    student = user.student_profile
    
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        roll_number = request.POST.get('roll_number', '').strip()
        branch = request.POST.get('branch')
        year = request.POST.get('year')
        
        # Check username
        if User.objects.filter(username=username).exclude(id=user.id).exists():
            messages.error(request, "Username already taken!")
            return render(request, 'accounts/edit_profile.html', {'user': user, 'student': student})
        
        # Check email
        if User.objects.filter(email=email).exclude(id=user.id).exists():
            messages.error(request, "Email already registered!")
            return render(request, 'accounts/edit_profile.html', {'user': user, 'student': student})
        
        # Update user
        user.username = username
        user.email = email
        user.save()
        
        # Update profile
        student.roll_number = roll_number
        student.branch = branch
        student.year = year
        student.save()
        
        messages.success(request, "Profile updated successfully!")
        return redirect('profile')
    
    context = {
        'user': user,
        'student': student,
    }
    return render(request, 'accounts/edit_profile.html', context)


@login_required
def change_password(request):
    """Change user password"""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Keep user logged in
            messages.success(request, "✅ Password changed successfully!")
            return redirect('profile')
        else:
            # Show specific error messages
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{error}")
            return render(request, 'accounts/change_password.html', {'form': form})
    else:
        form = PasswordChangeForm(request.user)
    
    return render(request, 'accounts/change_password.html', {'form': form})