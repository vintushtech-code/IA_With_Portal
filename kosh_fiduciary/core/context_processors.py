def firm_identity(request):
    """Statutory SEBI IA identity and navigation metadata injected into all templates."""
    return {
        'FIRM': {
            'name': 'Kosh Fiduciary Advisors Pvt. Ltd.',
            'short_name': 'Kosh Fiduciary',
            'tagline': 'Fee-Only SEBI-Registered Investment Adviser',
            'sebi_reg_no': 'INA000019482',
            'sebi_category': 'Non-Individual (Corporate) Investment Adviser',
            'sebi_validity': 'Perpetual (subject to periodic BASL renewal)',
            'basl_id': 'BASL-2184',
            'cin': 'U67190MH2021PTC364821',
            'principal_officer': 'Raghavendra Kulkarni, CFA, CFP',
            'principal_email': 'po@koshfiduciary.in',
            'principal_phone': '+91 22 4890 3100',
            'compliance_officer': 'Meera Deshmukh, ACS',
            'compliance_email': 'compliance@koshfiduciary.in',
            'grievance_email': 'grievance@koshfiduciary.in',
            'address': 'Suite 402, Maker Maxity, 4th North Avenue, Bandra Kurla Complex, Mumbai — 400051, Maharashtra',
            'sebi_regional_office': 'SEBI Bhavan, Plot No. C4-A, G Block, BKC, Mumbai — 400051',
            'scores_url': 'https://scores.sebi.gov.in',
            'smart_odr_url': 'https://smartodr.in',
        }
    }
