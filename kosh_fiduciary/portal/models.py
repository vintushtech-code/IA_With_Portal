from django.conf import settings
from django.db import models


class FamilyMember(models.Model):
    RELATION_CHOICES = [
        ('self', 'Primary Investor (Self)'),
        ('spouse', 'Spouse'),
        ('parent', 'Parent'),
        ('child', 'Child'),
        ('huf', 'HUF Account'),
    ]
    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='family_members')
    name = models.CharField(max_length=120)
    relation = models.CharField(max_length=20, choices=RELATION_CHOICES)
    pan_masked = models.CharField(max_length=12, blank=True)

    def __str__(self):
        return f"{self.name} ({self.get_relation_display()})"


class PortfolioHolding(models.Model):
    ASSET_CLASS_CHOICES = [
        ('equity_mf', 'Equity Mutual Fund'),
        ('debt_mf', 'Debt / Liquid Mutual Fund'),
        ('hybrid_mf', 'Hybrid / Multi-Asset Fund'),
        ('direct_equity', 'Direct Equity (NSE/BSE)'),
        ('gold_etf', 'Gold / Sovereign Gold Bond'),
        ('fixed_income', 'PPF / EPF / Bonds / FD'),
    ]
    HEALTH_CHOICES = [
        ('in_form', 'In-Form'),
        ('on_track', 'On-Track'),
        ('off_track', 'Off-Track'),
        ('out_of_form', 'Out-of-Form'),
    ]
    PLAN_CHOICES = [
        ('direct', 'Direct Plan'),
        ('regular', 'Regular Plan (Commission Leakage)'),
        ('na', 'Not Applicable'),
    ]
    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='holdings')
    family_member = models.ForeignKey(FamilyMember, on_delete=models.SET_NULL, null=True, blank=True)
    scheme_name = models.CharField(max_length=180)
    asset_class = models.CharField(max_length=20, choices=ASSET_CLASS_CHOICES)
    plan_type = models.CharField(max_length=12, choices=PLAN_CHOICES, default='direct')
    health_status = models.CharField(max_length=20, choices=HEALTH_CHOICES, default='in_form')
    invested_amount = models.DecimalField(max_digits=14, decimal_places=2)
    current_value = models.DecimalField(max_digits=14, decimal_places=2)
    xirr_percent = models.DecimalField(max_digits=6, decimal_places=2)
    benchmark_xirr = models.DecimalField(max_digits=6, decimal_places=2, default=12.40)
    monthly_sip = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.scheme_name} ({self.client.username})"

    @property
    def gain_amount(self):
        return self.current_value - self.invested_amount

    @property
    def gain_percent(self):
        if self.invested_amount:
            return round(((self.current_value - self.invested_amount) / self.invested_amount) * 100, 2)
        return 0


class FinancialGoal(models.Model):
    PRIORITY_CHOICES = [
        ('critical', 'Critical'),
        ('high', 'High'),
        ('moderate', 'Moderate'),
    ]
    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='goals')
    title = models.CharField(max_length=150)
    target_year = models.PositiveIntegerField()
    target_corpus = models.DecimalField(max_digits=14, decimal_places=2)
    current_allocated = models.DecimalField(max_digits=14, decimal_places=2)
    monthly_sip_required = models.DecimalField(max_digits=12, decimal_places=2)
    monthly_sip_active = models.DecimalField(max_digits=12, decimal_places=2)
    priority = models.CharField(max_length=15, choices=PRIORITY_CHOICES, default='high')

    @property
    def funded_percent(self):
        if self.target_corpus:
            return min(100, round(float(self.current_allocated) / float(self.target_corpus) * 100, 1))
        return 0

    def __str__(self):
        return f"{self.title} ({self.target_year})"


class RiskProfileAssessment(models.Model):
    CATEGORY_CHOICES = [
        ('conservative', 'Conservative (Capital Preservation)'),
        ('moderate', 'Moderate (Balanced Growth)'),
        ('growth', 'Growth (Equity Tilted)'),
        ('aggressive', 'Aggressive (High Conviction Equity)'),
    ]
    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='risk_profiles')
    score = models.PositiveIntegerField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    horizon_years = models.PositiveIntegerField(default=10)
    equity_target_pct = models.PositiveIntegerField(default=65)
    debt_target_pct = models.PositiveIntegerField(default=25)
    gold_cash_target_pct = models.PositiveIntegerField(default=10)
    ips_signed = models.BooleanField(default=True)
    assessed_on = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ['-assessed_on']


class AdvisoryRecommendation(models.Model):
    ACTION_CHOICES = [
        ('buy', 'Fresh Allocation / Buy'),
        ('hold', 'Hold & Continue SIP'),
        ('switch', 'Switch Regular -> Direct'),
        ('rebalance', 'Rebalance / Trim'),
        ('exit', 'Exit Underperformer'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Awaiting Client Acknowledgement'),
        ('acknowledged', 'Acknowledged by Client'),
        ('executed', 'Executed & Verified'),
    ]
    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='recommendations')
    action = models.CharField(max_length=15, choices=ACTION_CHOICES)
    instrument_name = models.CharField(max_length=180)
    rationale = models.TextField()
    amount_inr = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    issued_at = models.DateTimeField(auto_now_add=True)
    acknowledged_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-issued_at']


class FeeInvoice(models.Model):
    MODEL_CHOICES = [
        ('fixed', 'Fixed Fee (SEBI Cap ₹1,51,000/yr)'),
        ('aua', 'AUA-Based (SEBI Cap 2.5% p.a.)'),
    ]
    STATUS_CHOICES = [
        ('paid', 'Paid'),
        ('due', 'Due'),
    ]
    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='fee_invoices')
    invoice_number = models.CharField(max_length=30, unique=True)
    fee_model = models.CharField(max_length=15, choices=MODEL_CHOICES, default='fixed')
    period_label = models.CharField(max_length=60)
    base_fee = models.DecimalField(max_digits=10, decimal_places=2)
    gst_amount = models.DecimalField(max_digits=10, decimal_places=2)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='paid')
    issued_date = models.DateField()

    class Meta:
        ordering = ['-issued_date']


class VaultDocument(models.Model):
    DOC_TYPE_CHOICES = [
        ('plan', 'Comprehensive Financial Plan'),
        ('ips', 'Investment Policy Statement (IPS)'),
        ('review', 'Quarterly Portfolio Review'),
        ('tax', 'Capital Gains / Tax Pack'),
        ('agreement', 'Signed Advisory Agreement & MITC'),
    ]
    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='vault_documents')
    title = models.CharField(max_length=180)
    doc_type = models.CharField(max_length=20, choices=DOC_TYPE_CHOICES)
    financial_year = models.CharField(max_length=15, default='FY 2026-27')
    summary_note = models.CharField(max_length=240, blank=True)
    uploaded_at = models.DateField(auto_now_add=True)


class AdvisorMessage(models.Model):
    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='advisor_messages')
    sender_name = models.CharField(max_length=120)
    is_from_advisor = models.BooleanField(default=False)
    body = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['sent_at']
