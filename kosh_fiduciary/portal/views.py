from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from compliance.models import MITCAcknowledgement
from .models import (
    AdvisorMessage, AdvisoryRecommendation, FamilyMember, FeeInvoice,
    FinancialGoal, PortfolioHolding, RiskProfileAssessment, VaultDocument
)


@login_required
def dashboard_view(request):
    member_id = request.GET.get('member')
    family = FamilyMember.objects.filter(client=request.user)
    holdings = PortfolioHolding.objects.filter(client=request.user)
    if member_id:
        holdings = holdings.filter(family_member_id=member_id)

    total_invested = sum((h.invested_amount for h in holdings), Decimal('0'))
    total_current = sum((h.current_value for h in holdings), Decimal('0'))
    total_gain = total_current - total_invested
    total_sip = sum((h.monthly_sip for h in holdings), Decimal('0'))
    regular_count = holdings.filter(plan_type='regular').count()
    pending_recs = AdvisoryRecommendation.objects.filter(client=request.user, status='pending').count()
    goals = FinancialGoal.objects.filter(client=request.user)
    risk = RiskProfileAssessment.objects.filter(client=request.user).first()

    # Asset allocation summary
    alloc = {'Equity': Decimal('0'), 'Debt': Decimal('0'), 'Gold': Decimal('0')}
    for h in holdings:
        if h.asset_class in ('equity_mf', 'direct_equity', 'hybrid_mf'):
            alloc['Equity'] += h.current_value
        elif h.asset_class in ('debt_mf', 'fixed_income'):
            alloc['Debt'] += h.current_value
        else:
            alloc['Gold'] += h.current_value

    return render(request, 'portal/dashboard.html', {
        'family': family,
        'selected_member': member_id,
        'holdings': holdings[:5],
        'total_invested': total_invested,
        'total_current': total_current,
        'total_gain': total_gain,
        'total_sip': total_sip,
        'regular_count': regular_count,
        'pending_recs': pending_recs,
        'goals': goals,
        'risk': risk,
        'alloc': alloc,
    })


@login_required
def portfolio_view(request):
    holdings = PortfolioHolding.objects.filter(client=request.user)
    return render(request, 'portal/portfolio.html', {'holdings': holdings})


@login_required
def goals_view(request):
    goals = FinancialGoal.objects.filter(client=request.user)
    return render(request, 'portal/goals.html', {'goals': goals})


@login_required
def risk_profile_view(request):
    if request.method == 'POST':
        horizon = int(request.POST.get('horizon', 10))
        q1 = int(request.POST.get('q1', 15))
        q2 = int(request.POST.get('q2', 15))
        q3 = int(request.POST.get('q3', 15))
        q4 = int(request.POST.get('q4', 15))
        score = min(100, q1 + q2 + q3 + q4 + min(20, horizon))
        if score < 40:
            cat, eq, dt, gc = 'conservative', 30, 60, 10
        elif score < 65:
            cat, eq, dt, gc = 'moderate', 55, 35, 10
        elif score < 82:
            cat, eq, dt, gc = 'growth', 70, 20, 10
        else:
            cat, eq, dt, gc = 'aggressive', 85, 10, 5
        RiskProfileAssessment.objects.create(
            client=request.user, score=score, category=cat, horizon_years=horizon,
            equity_target_pct=eq, debt_target_pct=dt, gold_cash_target_pct=gc, ips_signed=True
        )
        messages.success(request, f'SEBI Risk Profile updated: {cat.title()} (Score {score}/100).')
        return redirect('portal:risk_profile')
    latest = RiskProfileAssessment.objects.filter(client=request.user).first()
    history = RiskProfileAssessment.objects.filter(client=request.user)
    return render(request, 'portal/risk_profile.html', {'latest': latest, 'history': history})


@login_required
def recommendations_view(request):
    recs = AdvisoryRecommendation.objects.filter(client=request.user)
    return render(request, 'portal/recommendations.html', {'recs': recs})


@login_required
def acknowledge_recommendation(request, rec_id):
    if request.method == 'POST':
        rec = get_object_or_404(AdvisoryRecommendation, id=rec_id, client=request.user)
        rec.status = 'acknowledged'
        rec.acknowledged_at = timezone.now()
        rec.save()
        messages.success(request, f'Recommendation "{rec.instrument_name}" acknowledged in SEBI audit log.')
    return redirect('portal:recommendations')


@login_required
def agreements_view(request):
    if request.method == 'POST':
        MITCAcknowledgement.objects.create(
            user=request.user, version='MITC-2026.1',
            ip_address=request.META.get('REMOTE_ADDR'), agreement_signed=True
        )
        messages.success(request, 'MITC & Advisory Agreement digitally acknowledged.')
        return redirect('portal:agreements')
    acks = MITCAcknowledgement.objects.filter(user=request.user).order_by('-acknowledged_at')
    invoices = FeeInvoice.objects.filter(client=request.user)
    return render(request, 'portal/agreements.html', {'acks': acks, 'invoices': invoices})


@login_required
def vault_view(request):
    docs = VaultDocument.objects.filter(client=request.user)
    return render(request, 'portal/vault.html', {'docs': docs})


@login_required
def messages_view(request):
    if request.method == 'POST':
        body = request.POST.get('body', '').strip()
        if body:
            AdvisorMessage.objects.create(
                client=request.user,
                sender_name=request.user.get_full_name() or request.user.username,
                is_from_advisor=False,
                body=body,
            )
            messages.success(request, 'Message sent to your Principal Officer.')
            return redirect('portal:messages')
    thread = AdvisorMessage.objects.filter(client=request.user)
    return render(request, 'portal/messages.html', {'thread': thread})
