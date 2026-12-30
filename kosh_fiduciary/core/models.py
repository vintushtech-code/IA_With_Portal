from django.db import models


class InsightArticle(models.Model):
    CATEGORY_CHOICES = [
        ('asset_allocation', 'Asset Allocation'),
        ('behavioural', 'Behavioural Finance'),
        ('tax_estate', 'Tax & Estate'),
        ('regulatory', 'SEBI & Fiduciary'),
    ]
    title = models.CharField(max_length=220)
    slug = models.SlugField(unique=True)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)
    summary = models.TextField()
    body = models.TextField()
    author_name = models.CharField(max_length=100, default='Raghavendra Kulkarni, CFA')
    read_minutes = models.PositiveIntegerField(default=6)
    published_date = models.DateField()
    is_featured = models.BooleanField(default=False)

    class Meta:
        ordering = ['-published_date']

    def __str__(self):
        return self.title


class CaseStudy(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    client_persona = models.CharField(max_length=120)
    initial_challenge = models.TextField()
    fiduciary_intervention = models.TextField()
    outcome_metrics = models.CharField(max_length=220)
    annual_fee_saved_inr = models.PositiveIntegerField(default=0)
    order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.title


class TeamMember(models.Model):
    name = models.CharField(max_length=120)
    designation = models.CharField(max_length=120)
    credentials = models.CharField(max_length=160)
    bio = models.TextField()
    is_principal_officer = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.name


class Testimonial(models.Model):
    client_name = models.CharField(max_length=120)
    client_role = models.CharField(max_length=120)
    quote = models.TextField()
    tenure_years = models.PositiveIntegerField(default=2)
    is_published = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.client_name} — {self.client_role}"
