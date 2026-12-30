from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = [
        ('client', 'Client'),
        ('advisor', 'Investment Adviser'),
        ('compliance', 'Compliance Officer'),
        ('admin', 'Super Admin'),
    ]
    KYC_CHOICES = [
        ('verified', 'CKYC Verified'),
        ('pending', 'Verification Pending'),
        ('expired', 'Re-KYC Required'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='client')
    phone = models.CharField(max_length=20, blank=True)
    pan_masked = models.CharField(max_length=12, blank=True, help_text='e.g. ABCDE****F')
    kyc_status = models.CharField(max_length=20, choices=KYC_CHOICES, default='verified')
    city = models.CharField(max_length=80, blank=True, default='Mumbai')
    two_factor_enabled = models.BooleanField(default=False)
    two_factor_code = models.CharField(max_length=6, blank=True)
    client_code = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"
