from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from compliance.models import GrievanceTicket
from .models import CaseStudy, InsightArticle, TeamMember, Testimonial


def home_view(request):
    return render(request, 'core/home.html', {
        'featured_insights': InsightArticle.objects.filter(is_featured=True)[:2],
        'case_studies': CaseStudy.objects.all()[:3],
        'testimonials': Testimonial.objects.filter(is_published=True)[:2],
    })


def about_view(request):
    return render(request, 'core/about.html', {
        'team': TeamMember.objects.all(),
    })


def services_view(request):
    return render(request, 'core/services.html')


def fees_view(request):
    return render(request, 'core/fees.html')


def insights_view(request):
    category = request.GET.get('category', '')
    articles = InsightArticle.objects.all()
    if category:
        articles = articles.filter(category=category)
    return render(request, 'core/insights.html', {
        'articles': articles,
        'active_category': category,
    })


def insight_detail_view(request, slug):
    article = get_object_or_404(InsightArticle, slug=slug)
    return render(request, 'core/insight_detail.html', {'article': article})


def case_studies_view(request):
    return render(request, 'core/case_studies.html', {
        'case_studies': CaseStudy.objects.all(),
        'testimonials': Testimonial.objects.filter(is_published=True),
    })


def contact_view(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        subject = request.POST.get('subject', '').strip()
        description = request.POST.get('description', '').strip()
        if name and email and subject and description:
            count = GrievanceTicket.objects.count() + 101
            ticket = GrievanceTicket.objects.create(
                ticket_id=f'KFA-GRV-{count}',
                complainant_name=name,
                email=email,
                phone=phone,
                subject=subject,
                description=description,
            )
            messages.success(
                request,
                f'Your inquiry/grievance ({ticket.ticket_id}) has been logged. Our Compliance Officer responds within 21 calendar days (typical SLA: 48 hours).'
            )
            return redirect('core:contact')
        messages.error(request, 'Please fill in all required fields.')
    return render(request, 'core/contact.html')
