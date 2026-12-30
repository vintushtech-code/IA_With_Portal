"""
Static Site Generator for Netlify Deployment of Kosh Fiduciary.
Runs Django migrations + seed_mvp_data, renders all public, calculator,
compliance, and seeded demo portal pages into ../netlify_dist/, and copies static/.
"""
import os
import shutil
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DIST_DIR = BASE_DIR.parent / 'netlify_dist'

sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()

from django.core.management import call_command
from django.test import Client
from calculators.views import CALCULATORS


def save_route(client, route_path):
    resp = client.get(route_path, follow=True)
    if resp.status_code != 200:
        raise RuntimeError(f'Route {route_path} returned {resp.status_code}')
    clean = route_path.strip('/')
    out_file = DIST_DIR / 'index.html' if not clean else DIST_DIR / clean / 'index.html'
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_bytes(resp.content)


def main():
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    call_command('migrate', verbosity=0)
    call_command('seed_mvp_data', verbosity=0)

    # Copy static assets
    shutil.copytree(BASE_DIR / 'static', DIST_DIR / 'static', dirs_exist_ok=True)

    client = Client(HTTP_HOST='localhost')

    public_routes = [
        '/', '/about/', '/services/', '/fees/', '/calculators/',
        '/insights/', '/insights/silent-math-of-trail-commissions/',
        '/insights/three-bucket-swp-early-retirement-india/',
        '/insights/why-25-mutual-funds-hurt-diversification/',
        '/insights/ltcg-stcg-debt-tax-aware-rebalancing/',
        '/insights/nps-tier1-vs-direct-elss-cxos/',
        '/insights/rnor-window-returning-nris/',
        '/case-studies/', '/consultation/', '/contact/',
        '/compliance/', '/compliance/investor-charter/', '/compliance/complaints/',
        '/compliance/mitc/', '/compliance/privacy-policy/',
        '/compliance/terms-and-conditions/', '/compliance/aml-kyc/',
        '/compliance/disclaimer/', '/accounts/login/', '/accounts/register/',
    ]
    public_routes += [f'/calculators/{c["slug"]}/' for c in CALCULATORS]

    for r in public_routes:
        save_route(client, r)

    # Sign in as demo client and export static portal preview pages
    client.get('/accounts/demo-login/')
    portal_routes = [
        '/portal/dashboard/', '/portal/portfolio/', '/portal/goals/',
        '/portal/risk-profile/', '/portal/recommendations/',
        '/portal/agreements/', '/portal/vault/', '/portal/messages/',
    ]
    for r in portal_routes:
        save_route(client, r)

    print(f'Netlify build complete: {len(public_routes) + len(portal_routes)} pages exported to {DIST_DIR}')


if __name__ == '__main__':
    main()
