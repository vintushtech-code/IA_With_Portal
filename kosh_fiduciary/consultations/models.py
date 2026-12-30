from django.db import models


class ConsultationBooking(models.Model):
    TOPIC_CHOICES = [
        ('portfolio_audit', 'Existing Portfolio & Commission Leakage Audit'),
        ('comprehensive_plan', 'Comprehensive Fee-Only Financial Plan'),
        ('retirement_swp', 'Retirement Corpus & SWP Structuring'),
        ('nri_advisory', 'NRI Cross-Border & Repatriation Planning'),
    ]
    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('pending', 'Pending Confirmation'),
        ('completed', 'Completed'),
    ]
    reference_code = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    city = models.CharField(max_length=80, default='Mumbai')
    topic = models.CharField(max_length=30, choices=TOPIC_CHOICES)
    preferred_date = models.DateField()
    preferred_slot = models.CharField(max_length=30)
    investable_surplus_band = models.CharField(max_length=60, default='₹25L – ₹1Cr')
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.reference_code} — {self.full_name}"
