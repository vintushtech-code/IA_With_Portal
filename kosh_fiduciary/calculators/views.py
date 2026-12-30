from django.http import Http404
from django.shortcuts import render

CALCULATORS = [
    {'slug': 'sip', 'title': 'SIP Wealth Calculator', 'category': 'Core Wealth', 'desc': 'Project monthly Systematic Investment Plan corpus with optional inflation adjustment.'},
    {'slug': 'step-up-sip', 'title': 'Step-Up SIP Calculator', 'category': 'Core Wealth', 'desc': 'Model annual percentage or fixed ₹ salary-linked step-ups in monthly SIPs.'},
    {'slug': 'lumpsum', 'title': 'Lumpsum Compounding Calculator', 'category': 'Core Wealth', 'desc': 'Estimate future value of one-time capital deployment over 1–35 years.'},
    {'slug': 'cagr-xirr', 'title': 'CAGR & XIRR Return Calculator', 'category': 'Core Wealth', 'desc': 'Compute true annualized CAGR or multi-cashflow XIRR across irregular investments.'},
    {'slug': 'cost-of-delay', 'title': 'Power of Compounding & Cost of Delay', 'category': 'Core Wealth', 'desc': 'Quantify the exact rupee wealth lost by delaying your SIP start by 1–10 years.'},
    {'slug': 'retirement', 'title': 'Retirement Corpus & Longevity Planner', 'category': 'Retirement & Cashflow', 'desc': 'Inflation-adjusted retirement corpus target and post-retirement survival horizon.'},
    {'slug': 'swp', 'title': 'SWP (Systematic Withdrawal Plan)', 'category': 'Retirement & Cashflow', 'desc': 'Test monthly retirement withdrawals against corpus return and inflation.'},
    {'slug': 'epf-ppf-nps', 'title': 'EPF / PPF / NPS / Gratuity Estimator', 'category': 'Retirement & Cashflow', 'desc': 'Project statutory fixed-income and pension accumulation up to retirement.'},
    {'slug': 'goal-crorepati', 'title': 'Goal Planner & Crorepati Target', 'category': 'Goal Planning', 'desc': 'Reverse-engineer required monthly SIP to hit ₹1 Cr, ₹5 Cr, or education targets.'},
    {'slug': 'home-emi', 'title': 'Home Affordability & Loan EMI', 'category': 'Goal Planning', 'desc': 'Calculate safe EMI-to-income ratio, total interest outgo, and amortization.'},
    {'slug': 'prepay-vs-sip', 'title': 'Home Loan Prepayment vs. SIP Arbitrage', 'category': 'Goal Planning', 'desc': 'Compare post-tax wealth impact of prepaying mortgage vs. investing in Direct Equity MF.'},
    {'slug': 'mf-health-overlap', 'title': 'MF Portfolio Health & Overlap Check', 'category': 'Portfolio Diagnostics', 'desc': 'Score schemes into In-Form, On-Track, Off-Track, or Out-of-Form & check overlap.'},
    {'slug': 'regular-vs-direct', 'title': 'Regular vs. Direct Commission Leakage', 'category': 'Portfolio Diagnostics', 'desc': 'Measure 1.0%–1.5% annual trail commission drag compounding over 10–25 years.'},
    {'slug': 'asset-allocation', 'title': 'Asset Allocation & Risk Profiler', 'category': 'Portfolio Diagnostics', 'desc': 'Derive SEBI-aligned Equity / Debt / Gold bands from horizon and drawdown tolerance.'},
    {'slug': 'net-worth', 'title': 'Personal Net Worth Balance Sheet', 'category': 'Portfolio Diagnostics', 'desc': 'Aggregate financial & physical assets against loans to compute true liquid net worth.'},
    {'slug': 'hlv-insurance', 'title': 'Human Life Value (HLV) & Term Cover', 'category': 'Tax & Protection', 'desc': 'Compute income-replacement + liability coverage needed to protect dependents.'},
    {'slug': 'emergency-fund', 'title': 'Emergency Fund Runway Calculator', 'category': 'Tax & Protection', 'desc': 'Size liquid & arbitrage reserves for 6–12 months of essential household expenses.'},
    {'slug': 'tax-ltcg-stcg', 'title': 'ELSS & Capital Gains (LTCG/STCG) Estimator', 'category': 'Tax & Protection', 'desc': 'Estimate India Equity LTCG (12.5% above ₹1.25L) and STCG (20%) tax liability.'},
]

CALC_MAP = {c['slug']: c for c in CALCULATORS}


def calculator_hub_view(request):
    return render(request, 'calculators/hub.html', {'calculators': CALCULATORS})


def calculator_detail_view(request, slug):
    calc = CALC_MAP.get(slug)
    if not calc:
        raise Http404('Calculator not found')
    return render(request, 'calculators/detail.html', {
        'calc': calc,
        'all_calculators': CALCULATORS,
    })
