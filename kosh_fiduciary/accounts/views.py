from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import redirect, render
from .models import User


def login_view(request):
    if request.user.is_authenticated:
        return redirect('portal:dashboard')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect(request.GET.get('next') or 'portal:dashboard')
        messages.error(request, 'Invalid client ID / username or password.')
    return render(request, 'accounts/login.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('portal:dashboard')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        phone = request.POST.get('phone', '').strip()
        password = request.POST.get('password', '')
        if not username or not email or not password:
            messages.error(request, 'All required fields must be completed.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'This username is already registered.')
        else:
            user = User.objects.create_user(
                username=username, email=email, password=password,
                first_name=first_name, last_name=last_name, phone=phone,
                role='client', kyc_status='pending',
                client_code=f'KFA-2026-{User.objects.count() + 120:04d}'
            )
            login(request, user)
            messages.success(request, 'Client account created. Complete your Risk Profile & MITC acknowledgement.')
            return redirect('portal:dashboard')
    return render(request, 'accounts/register.html')


def demo_client_login(request):
    user = User.objects.filter(username='arjun.mehta').first()
    if user:
        login(request, user)
        messages.info(request, 'Signed in as Arjun Mehta (Demo Family Client Account).')
        return redirect('portal:dashboard')
    messages.error(request, 'Demo account not seeded yet.')
    return redirect('accounts:login')


def logout_view(request):
    logout(request)
    return redirect('core:home')
