from datetime import date
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import User
from core.models import InsightArticle, CaseStudy, TeamMember, Testimonial
from compliance.models import MonthlyComplaintRecord, GrievanceTicket, MITCAcknowledgement
from portal.models import (
    FamilyMember, PortfolioHolding, FinancialGoal, RiskProfileAssessment,
    AdvisoryRecommendation, FeeInvoice, VaultDocument, AdvisorMessage
)
from consultations.models import ConsultationBooking


class Command(BaseCommand):
    help = 'Seed realistic Indian SEBI IA data for Kosh Fiduciary public website and client portal'

    def handle(self, *args, **options):
        # 1. Users: SuperAdmin, Advisor, Demo Client
        admin_user, _ = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'po@koshfiduciary.in',
                'first_name': 'Raghavendra',
                'last_name': 'Kulkarni',
                'role': 'admin',
                'is_staff': True,
                'is_superuser': True,
                'kyc_status': 'verified',
            }
        )
        admin_user.set_password('KoshAdmin@2026')
        admin_user.save()

        client, _ = User.objects.get_or_create(
            username='arjun.mehta',
            defaults={
                'email': 'arjun.mehta@example.in',
                'first_name': 'Arjun',
                'last_name': 'Mehta',
                'role': 'client',
                'phone': '+91 98201 44120',
                'pan_masked': 'ABCPM****K',
                'kyc_status': 'verified',
                'city': 'Bengaluru',
                'client_code': 'KFA-2024-0118',
            }
        )
        client.set_password('ClientDemo@2026')
        client.save()

        # 2. Team Members
        TeamMember.objects.all().delete()
        TeamMember.objects.bulk_create([
            TeamMember(
                name='Raghavendra Kulkarni, CFA, CFP',
                designation='Founder & Principal Officer',
                credentials='SEBI IA Principal Officer • CFA Charterholder • 16 Yrs Institutional Asset Allocation',
                bio='Former Head of Portfolio Strategy at a Mumbai institutional desk. Founded Kosh Fiduciary in 2021 to bring conflict-free, fee-only fiduciary rigour to Indian families and founders.',
                is_principal_officer=True,
                order=1,
            ),
            TeamMember(
                name='Meera Deshmukh, ACS, LL.B',
                designation='Head of Compliance & Grievance Officer',
                credentials='Associate Company Secretary • NISM Series X-A & X-B Certified',
                bio='Leads SEBI IA regulatory governance, BASL reporting, risk-profiling audit trails, and 21-day investor grievance resolution.',
                is_principal_officer=False,
                order=2,
            ),
            TeamMember(
                name='Vikramaditya Nair, FRM',
                designation='Director — Quantitative Research & Tax',
                credentials='FRM • NISM Series V-A & X-B • Direct Equity & Debt Yield Structuring',
                bio='Oversees rolling-return fund diagnostics, tax-loss harvesting, and cross-border NRI repatriation frameworks.',
                is_principal_officer=False,
                order=3,
            ),
        ])

        # 3. Case Studies
        CaseStudy.objects.all().delete()
        CaseStudy.objects.bulk_create([
            CaseStudy(
                title='Consolidating 29 Regular Mutual Funds into a 6-Fund Direct Core',
                slug='consolidating-29-regular-funds-to-direct',
                client_persona='Senior Engineering Director, Bengaluru (Age 39)',
                initial_challenge='Accumulated 29 overlapping regular-plan schemes across 4 bank distributors with 1.18% average embedded trail commission and 64% large-cap overlap.',
                fiduciary_intervention='Executed phased LTCG-harvested switch to 6 Direct Plan index and flexi-cap/debt funds aligned to a 70:25:5 IPS.',
                outcome_metrics='₹1.94L/yr commission leakage eliminated • Overlap reduced from 64% to 18% • +1.12% net XIRR uplift',
                annual_fee_saved_inr=194000,
                order=1,
            ),
            CaseStudy(
                title='Post-Exit Liquidity & 3-Bucket SWP Architecture for a Founder Family',
                slug='founder-exit-swp-architecture',
                client_persona='SaaS Co-Founder, Pune (Age 47)',
                initial_challenge='₹8.4 Cr post-exit liquidity sitting idle in savings/FDs facing 30%+ tax drag and no inflation-hedged cashflow plan.',
                fiduciary_intervention='Structured a 3-bucket SWP ladder (2-yr Liquid/Arbitrage, 5-yr Short-Duration Debt, Long-Term Direct Equity) with Sovereign Gold hedge.',
                outcome_metrics='3.4% tax-efficient annual withdrawal • Effective tax drag cut by 42% • 30-year corpus survival probability 96%',
                annual_fee_saved_inr=420000,
                order=2,
            ),
            CaseStudy(
                title='NRI Repatriation & India Retirement Corpus Structuring',
                slug='nri-repatriation-retirement-plan',
                client_persona='Principal Architect, Singapore -> Returning to Hyderabad (Age 44)',
                initial_challenge='Fragmented NRE/NRO FDs, uncompliant US/SG PFIC exposure, and unclear RNOR tax window.',
                fiduciary_intervention='Mapped 24-month RNOR transition, consolidated NRE FDs into low-cost Direct Debt & Index sleeves, and established FEMA-compliant gifting.',
                outcome_metrics='₹3.1L/yr tax efficiency gain during RNOR • Unified family balance sheet across 3 jurisdictions',
                annual_fee_saved_inr=310000,
                order=3,
            ),
        ])

        # 4. Testimonials
        Testimonial.objects.all().delete()
        Testimonial.objects.bulk_create([
            Testimonial(
                client_name='Siddharth & Ananya Rao',
                client_role='VP Product, Bengaluru • Clients since 2022',
                quote='Moving from a bank wealth manager to Kosh Fiduciary saved us nearly ₹2.1 lakh a year in hidden regular-plan commissions. More importantly, every single recommendation comes with a written rationale.',
                tenure_years=4,
            ),
            Testimonial(
                client_name='Dr. Kavita Iyer',
                client_role='Senior Cardiologist, Chennai • Client since 2023',
                quote='I never had time to track 18 funds and insurance policies. Their quarterly IPS reviews and flat-fee structure mean I never wonder whether an advisor is selling me a product for a commission.',
                tenure_years=3,
            ),
        ])

        # 5. Insight Articles
        InsightArticle.objects.all().delete()
        InsightArticle.objects.bulk_create([
            InsightArticle(
                title='The Silent Math of 1.15% Trail Commissions Over 20 Years',
                slug='silent-math-of-trail-commissions',
                category='regulatory',
                summary='Why a seemingly small 1.15% annual distribution commission in Regular Mutual Funds erodes nearly 22% of your terminal retirement corpus.',
                body='Most Indian retail investors assume "Zero Account Opening Fee" means investing is free. In Regular Plans, an embedded 0.85% to 1.45% annual trail commission is deducted from your NAV every single day—whether markets rise or fall. On a ₹50,000 monthly SIP compounding at 12% gross over 20 years, a 1.15% fee drag costs over ₹68 lakh in lost terminal wealth. Under a SEBI-Registered Fee-Only IA model, you invest strictly in Direct Plans and pay a transparent, capped advisory fee.',
                read_minutes=5,
                published_date=date(2026, 12, 12),
                is_featured=True,
            ),
            InsightArticle(
                title='Designing a 3-Bucket SWP for Early Retirement in India',
                slug='three-bucket-swp-early-retirement-india',
                category='asset_allocation',
                summary='Sequence-of-returns risk is the #1 threat to early retirees. Here is how we structure Arbitrage, Short-Duration Debt, and Equity buckets.',
                body='Drawing a fixed monthly income from a volatile 100% equity portfolio during a 20% market drawdown permanently impairs capital. By isolating 24 months of living expenses in Arbitrage/Liquid funds (Bucket 1) and 5 years in high-credit-quality Short-Term Debt (Bucket 2), your Equity sleeve (Bucket 3) never faces forced selling during bear markets.',
                read_minutes=7,
                published_date=date(2026, 11, 28),
                is_featured=True,
            ),
            InsightArticle(
                title='Why 25 Mutual Funds Give You Worse Diversification Than 5',
                slug='why-25-mutual-funds-hurt-diversification',
                category='behavioural',
                summary='Portfolio clutter creates closet-indexing, tax friction, and behavioural panic. A disciplined 5-to-7 fund core outperforms.',
                body='When we audit incoming client portfolios, the median holding count is 21 schemes. On decomposing underlying NSE stock weights, over 62% of capital is concentrated in the same top 25 Nifty stocks—while the investor pays multiple expense ratios and struggles to rebalance.',
                read_minutes=4,
                published_date=date(2026, 11, 9),
                is_featured=False,
            ),
            InsightArticle(
                title='LTCG 12.5%, STCG 20% & Debt Slab Rules: Tax-Aware Rebalancing',
                slug='ltcg-stcg-debt-tax-aware-rebalancing',
                category='tax_estate',
                summary='How to use the ₹1.25 lakh annual Equity LTCG exemption to transition out of Regular Plans with minimal tax friction.',
                body='Every financial year, Indian resident investors receive a ₹1,25,000 exemption on Long-Term Capital Gains from equity-oriented mutual funds. Rather than switching an entire ₹40 lakh Regular portfolio in one shot and triggering 12.5% LTCG tax, a phased March-April split across two financial years captures ₹2.50 lakh of tax-free gains while immediately halting ongoing trail commissions on new SIPs.',
                read_minutes=6,
                published_date=date(2026, 10, 22),
                is_featured=False,
            ),
            InsightArticle(
                title='NPS Tier-1 vs. Direct ELSS: Where Should Salaried CXOs Allocate?',
                slug='nps-tier1-vs-direct-elss-cxos',
                category='tax_estate',
                summary='Under the New Tax Regime, corporate NPS (80CCD(2) up to 14% of basic) remains one of the few surviving tax shelters.',
                body='With the New Tax Regime now the default for most high-income salaried executives, Section 80C deductions via ELSS have lost their marginal tax shield. However, Employer Corporate NPS under Section 80CCD(2) up to 14% of Basic Salary remains deductible—making it a potent debt-and-equity retirement sleeve when paired with a Direct Equity core outside NPS.',
                read_minutes=5,
                published_date=date(2026, 10, 4),
                is_featured=False,
            ),
            InsightArticle(
                title='The RNOR Window: A 24-Month Tax Blueprint for Returning NRIs',
                slug='rnor-window-returning-nris',
                category='asset_allocation',
                summary='Returning Indians get 1–3 years of Resident but Not Ordinarily Resident status. Sequencing NRE/FCNR and overseas RSUs is critical.',
                body='When an NRI relocates to Bengaluru, Mumbai, or Hyderabad, Resident but Not Ordinarily Resident (RNOR) status shields foreign-sourced dividends, RSUs, and NRE/FCNR interest from Indian tax during the transition window. Resetting cost-basis on overseas ETFs and converting NRE FDs before Resident Ordinary (ROR) status kicks in can save 20%–30% in avoidable tax.',
                read_minutes=7,
                published_date=date(2026, 9, 18),
                is_featured=False,
            ),
        ])

        # 6. SEBI Annexure B Monthly Complaint Records
        MonthlyComplaintRecord.objects.all().delete()
        MonthlyComplaintRecord.objects.bulk_create([
            MonthlyComplaintRecord(month_label='November 2026', year=2026, month_num=11, source='direct', pending_at_start=0, received=1, resolved=1, pending_at_end=0, avg_resolution_days=Decimal('4.0')),
            MonthlyComplaintRecord(month_label='November 2026', year=2026, month_num=11, source='scores', pending_at_start=0, received=0, resolved=0, pending_at_end=0, avg_resolution_days=Decimal('0.0')),
            MonthlyComplaintRecord(month_label='November 2026', year=2026, month_num=11, source='other', pending_at_start=0, received=0, resolved=0, pending_at_end=0, avg_resolution_days=Decimal('0.0')),
            MonthlyComplaintRecord(month_label='October 2026', year=2026, month_num=10, source='direct', pending_at_start=0, received=0, resolved=0, pending_at_end=0, avg_resolution_days=Decimal('0.0')),
            MonthlyComplaintRecord(month_label='October 2026', year=2026, month_num=10, source='scores', pending_at_start=0, received=0, resolved=0, pending_at_end=0, avg_resolution_days=Decimal('0.0')),
            MonthlyComplaintRecord(month_label='October 2026', year=2026, month_num=10, source='other', pending_at_start=0, received=0, resolved=0, pending_at_end=0, avg_resolution_days=Decimal('0.0')),
        ])

        # 7. Portal Data for Demo Client (arjun.mehta)
        FamilyMember.objects.filter(client=client).delete()
        fm_self = FamilyMember.objects.create(client=client, name='Arjun Mehta', relation='self', pan_masked='ABCPM****K')
        fm_spouse = FamilyMember.objects.create(client=client, name='Neha Mehta', relation='spouse', pan_masked='DEFPN****M')

        PortfolioHolding.objects.filter(client=client).delete()
        PortfolioHolding.objects.bulk_create([
            PortfolioHolding(client=client, family_member=fm_self, scheme_name='UTI Nifty 50 Index Fund — Direct Growth', asset_class='equity_mf', plan_type='direct', health_status='in_form', invested_amount=Decimal('1850000'), current_value=Decimal('2490000'), xirr_percent=Decimal('15.80'), benchmark_xirr=Decimal('13.40'), monthly_sip=Decimal('45000')),
            PortfolioHolding(client=client, family_member=fm_self, scheme_name='Parag Parikh Flexi Cap Fund — Direct Growth', asset_class='equity_mf', plan_type='direct', health_status='in_form', invested_amount=Decimal('1420000'), current_value=Decimal('1985000'), xirr_percent=Decimal('17.45'), benchmark_xirr=Decimal('14.10'), monthly_sip=Decimal('35000')),
            PortfolioHolding(client=client, family_member=fm_spouse, scheme_name='HDFC Mid-Cap Opportunities — Direct Growth', asset_class='equity_mf', plan_type='direct', health_status='on_track', invested_amount=Decimal('950000'), current_value=Decimal('1265000'), xirr_percent=Decimal('16.10'), benchmark_xirr=Decimal('15.50'), monthly_sip=Decimal('25000')),
            PortfolioHolding(client=client, family_member=fm_self, scheme_name='ICICI Pru Corporate Bond Fund — Direct Growth', asset_class='debt_mf', plan_type='direct', health_status='on_track', invested_amount=Decimal('1200000'), current_value=Decimal('1415000'), xirr_percent=Decimal('7.65'), benchmark_xirr=Decimal('7.20'), monthly_sip=Decimal('20000')),
            PortfolioHolding(client=client, family_member=fm_spouse, scheme_name='Legacy Bank Large Cap — Regular Growth', asset_class='equity_mf', plan_type='regular', health_status='out_of_form', invested_amount=Decimal('680000'), current_value=Decimal('762000'), xirr_percent=Decimal('8.90'), benchmark_xirr=Decimal('13.40'), monthly_sip=Decimal('0')),
            PortfolioHolding(client=client, family_member=fm_self, scheme_name='Sovereign Gold Bond (2022-23 Series I)', asset_class='gold_etf', plan_type='na', health_status='in_form', invested_amount=Decimal('500000'), current_value=Decimal('715000'), xirr_percent=Decimal('14.20'), benchmark_xirr=Decimal('12.00'), monthly_sip=Decimal('0')),
        ])

        FinancialGoal.objects.filter(client=client).delete()
        FinancialGoal.objects.bulk_create([
            FinancialGoal(client=client, title='Financial Independence & Retirement Corpus', target_year=2042, target_corpus=Decimal('65000000'), current_allocated=Decimal('5420000'), monthly_sip_required=Decimal('95000'), monthly_sip_active=Decimal('90000'), priority='critical'),
            FinancialGoal(client=client, title='Daughter Undergraduate Education (Global)', target_year=2036, target_corpus=Decimal('18000000'), current_allocated=Decimal('2150000'), monthly_sip_required=Decimal('42000'), monthly_sip_active=Decimal('35000'), priority='high'),
            FinancialGoal(client=client, title='Debt-Free Home Upgrade Downpayment', target_year=2029, target_corpus=Decimal('4500000'), current_allocated=Decimal('1062000'), monthly_sip_required=Decimal('45000'), monthly_sip_active=Decimal('0'), priority='moderate'),
        ])

        RiskProfileAssessment.objects.filter(client=client).delete()
        RiskProfileAssessment.objects.create(
            client=client, score=74, category='growth', horizon_years=15,
            equity_target_pct=70, debt_target_pct=20, gold_cash_target_pct=10, ips_signed=True
        )

        AdvisoryRecommendation.objects.filter(client=client).delete()
        AdvisoryRecommendation.objects.bulk_create([
            AdvisoryRecommendation(
                client=client, action='switch',
                instrument_name='Legacy Bank Large Cap (Regular) -> UTI Nifty 50 Index (Direct)',
                rationale='Scheme has underperformed Nifty 50 TRI by 450 bps over 3 years while charging 1.24% regular trail commission. LTCG exemption of ₹1.25L available this FY.',
                amount_inr=Decimal('762000'), status='pending'
            ),
            AdvisoryRecommendation(
                client=client, action='buy',
                instrument_name='Step-Up SIP +₹5,000/mo in Parag Parikh Flexi Cap (Direct)',
                rationale='Closes the ₹5,000/mo retirement SIP gap identified in Q3 FY26-27 review.',
                amount_inr=Decimal('5000'), status='acknowledged', acknowledged_at=timezone.now()
            ),
        ])

        FeeInvoice.objects.filter(client=client).delete()
        FeeInvoice.objects.create(
            client=client, invoice_number='KFA/2026-27/0418', fee_model='fixed',
            period_label='Annual Retainer (FY 2026-27)', base_fee=Decimal('45000.00'),
            gst_amount=Decimal('8100.00'), total_amount=Decimal('53100.00'),
            status='paid', issued_date=date(2026, 4, 10)
        )

        VaultDocument.objects.filter(client=client).delete()
        VaultDocument.objects.bulk_create([
            VaultDocument(client=client, title='Comprehensive Wealth & IPS Plan v2.1', doc_type='plan', financial_year='FY 2026-27', summary_note='70:20:10 strategic asset allocation & 3-goal funding roadmap'),
            VaultDocument(client=client, title='Signed SEBI IA Advisory Agreement & MITC', doc_type='agreement', financial_year='FY 2026-27', summary_note='Fixed-fee retainer ₹45,000 + GST; zero-commission declaration'),
            VaultDocument(client=client, title='Q2 FY26-27 Portfolio Diagnostics & Tax Pack', doc_type='review', financial_year='FY 2026-27', summary_note='XIRR 14.9% vs Benchmark 12.6%; 1 Regular fund flagged for exit'),
        ])

        AdvisorMessage.objects.filter(client=client).delete()
        AdvisorMessage.objects.bulk_create([
            AdvisorMessage(client=client, sender_name='Raghavendra Kulkarni, CFA', is_from_advisor=True, body='Hi Arjun, we have uploaded your Q2 portfolio diagnostics. Please review the switch recommendation for the Legacy Bank Regular fund before March 20 to utilize your ₹1.25L LTCG exemption.'),
            AdvisorMessage(client=client, sender_name='Arjun Mehta', is_from_advisor=False, body='Thanks Raghavendra, reviewing it with Neha tonight and will acknowledge on the portal.'),
        ])

        MITCAcknowledgement.objects.get_or_create(user=client, version='MITC-2026.1', defaults={'ip_address': '127.0.0.1', 'agreement_signed': True})

        ConsultationBooking.objects.get_or_create(
            reference_code='KFA-BK-8492',
            defaults={
                'full_name': 'Vikram Sethi',
                'email': 'vikram.sethi@example.in',
                'phone': '+91 98112 33409',
                'city': 'Gurugram',
                'topic': 'portfolio_audit',
                'preferred_date': date(2027, 1, 5),
                'preferred_slot': '11:00 AM IST',
                'investable_surplus_band': '₹1Cr – ₹3Cr',
                'status': 'confirmed',
            }
        )
        self.stdout.write(self.style.SUCCESS('Successfully seeded Kosh Fiduciary MVP data.'))
