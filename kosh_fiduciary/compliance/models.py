from django.conf import settings
from django.db import models


class MonthlyComplaintRecord(models.Model):
    """SEBI Annexure B monthly investor complaint table (updated by 7th of each month)."""
    SOURCE_CHOICES = [
        ('direct', 'Directly from Investors'),
        ('scores', 'SEBI (SCORES 2.0)'),
        ('other', 'Other Sources (if any)'),
    ]
    month_label = models.CharField(max_length=40, help_text='e.g. November 2026')
    year = models.PositiveIntegerField(default=2026)
    month_num = models.PositiveIntegerField(default=11)
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    pending_at_start = models.PositiveIntegerField(default=0)
    received = models.PositiveIntegerField(default=0)
    resolved = models.PositiveIntegerField(default=0)
    pending_at_end = models.PositiveIntegerField(default=0)
    avg_resolution_days = models.DecimalField(max_digits=5, decimal_places=1, default=0.0)

    class Meta:
        ordering = ['-year', '-month_num', 'source']

    def __str__(self):
        return f"{self.month_label} — {self.get_source_display()}"


class GrievanceTicket(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open (Within 21-Day SLA)'),
        ('in_review', 'Under Compliance Review'),
        ('resolved', 'Resolved'),
        ('escalated_scores', 'Escalated to SCORES 2.0'),
    ]
    ticket_id = models.CharField(max_length=20, unique=True)
    complainant_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    subject = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    resolution_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.ticket_id} — {self.subject}"


class MITCAcknowledgement(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='mitc_acks')
    version = models.CharField(max_length=20, default='MITC-2026.1')
    acknowledged_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    agreement_signed = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.username} — {self.version}"
