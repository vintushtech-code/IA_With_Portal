from django.shortcuts import render
from .models import MonthlyComplaintRecord


def compliance_hub_view(request):
    latest_complaints = MonthlyComplaintRecord.objects.filter(year=2026, month_num=11)
    return render(request, 'compliance/hub.html', {'latest_complaints': latest_complaints})


def investor_charter_view(request):
    return render(request, 'compliance/investor_charter.html')


def complaints_view(request):
    records = MonthlyComplaintRecord.objects.all()
    return render(request, 'compliance/complaints.html', {'records': records})


def mitc_view(request):
    return render(request, 'compliance/mitc.html')


def legal_page_view(request, doc_key):
    titles = {
        'privacy': 'Privacy & Data Protection Policy',
        'terms': 'Terms & Conditions of Advisory Engagement',
        'aml': 'AML / PMLA & CKYC Compliance Policy',
        'disclaimer': 'Statutory Risk Disclosures & Regulatory Disclaimer',
    }
    return render(request, 'compliance/legal_doc.html', {
        'doc_key': doc_key,
        'doc_title': titles.get(doc_key, 'Statutory Disclosure'),
    })
