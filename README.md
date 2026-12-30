# Kosh Fiduciary — SEBI-Registered Investment Adviser Website & Client Portal

A full-stack, multi-page **SEBI-Registered Investment Adviser (IA)** website and authenticated **Client Portal** built with **Django 5.2**, featuring an institutional Indian private wealth editorial design, **18 interactive financial calculators**, a **SEBI IA Compliance Hub**, and a role-gated **Client Portal**.

---

## Key Features

### 1. Multi-Page Public Website (`kosh_fiduciary/`)
* **Home (`/`):** SEBI IA registration & BASL statutory strip, Fee-Only IA vs. Commission-Driven Distribution comparison, 30-day onboarding timeline, live Regular-vs-Direct Commission Leakage mini-calculator, client segments, case studies, and FAQ accordion.
* **About & Governance (`/about/`):** Principal Officer, Compliance Officer, Quantitative Research Director, and zero-commission fiduciary pledge.
* **Advisory Services (`/services/`) & Fee Schedule (`/fees/`):** Comprehensive Financial Planning, Regular-to-Direct Transition, 3-Bucket SWP, NRI RNOR Planning, and SEBI-capped fee structures (`≤ ₹1,51,000/yr` Fixed Fee or `≤ 2.50% p.a.` AUA).
* **Research & Insights (`/insights/`):** Filterable wealth, tax (LTCG 12.5% / STCG 20% / Corporate NPS), and NRI memos.
* **Case Studies (`/case-studies/`), Discovery Call Booking & Tracker (`/consultation/`), Contact & 21-Day Grievance Desk (`/contact/`).**

### 2. 18 Interactive Financial Calculators (`/calculators/`)
Includes category filtering, keyword search, worked presets, SVG growth charts, year-by-year breakdown tables, **CSV export**, and **Print / Save PDF**:
* **Core Wealth:** SIP, Step-Up SIP, Lumpsum, CAGR & XIRR, Power of Compounding & Cost of Delay
* **Retirement & Cashflow:** Retirement Corpus & Longevity, SWP, EPF/PPF/NPS/Gratuity
* **Goal Planning:** Goal Planner & Crorepati Target, Home Affordability & EMI, Home Loan Prepayment vs. SIP Arbitrage
* **Portfolio Diagnostics:** MF Health & Overlap Check (*In-Form / On-Track / Off-Track / Out-of-Form*), Regular vs. Direct Commission Leakage, Asset Allocation & Risk Profiler, Personal Net Worth
* **Tax & Protection:** Human Life Value (HLV) & Term Cover, Emergency Fund Runway, ELSS & Capital Gains (LTCG/STCG) Estimator

### 3. SEBI IA Compliance Hub (`/compliance/`)
* **Investor Charter** (`/compliance/investor-charter/`)
* **Monthly Investor Complaints Table — Annexure B** (`/compliance/complaints/`)
* **Most Important Terms & Conditions — MITC** (`/compliance/mitc/`)
* **3-Tier Grievance Escalation Matrix:** Direct IA (21-day SLA) → **SCORES 2.0** → **SMART ODR**
* **Statutory Policies:** Privacy Policy, Terms & Conditions, AML/KYC, and Risk Disclaimers

### 4. Authenticated Client Portal (`/portal/`)
* **Wealth Overview (`/portal/dashboard/`):** Family-member switcher, consolidated Net Worth, asset allocation, and action alerts.
* **Portfolio & Health (`/portal/portfolio/`):** Holdings table with *In-Form / On-Track / Off-Track / Out-of-Form* tags, Regular-vs-Direct leakage flags, and CAS CSV/JSON import simulator.
* **Goals (`/portal/goals/`):** Funded progress bars and per-goal "What-If SIP Boost" simulator.
* **Risk Profile & IPS (`/portal/risk-profile/`):** SEBI-mandated suitability questionnaire and IPS history.
* **Advisory Audit Log (`/portal/recommendations/`):** Timestamped recommendations with client acknowledgement.
* **MITC & Fee Invoices (`/portal/agreements/`), Document Vault (`/portal/vault/`), and Advisor Desk (`/portal/messages/`).**

---

## Local Setup

```powershell
cd kosh_fiduciary
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_mvp_data
python manage.py runserver
```

### Demo Credentials (Seeded)
* **Client Portal (`/accounts/login/`):** `arjun.mehta` / `ClientDemo@2026` (or click **One-Click Demo Client Login**)
* **Admin Console (`/kosh-governance-vault/`):** `admin` / `KoshAdmin@2026`

---

## One-Click Render Deployment (Full Dynamic Django + PostgreSQL)

`render.yaml` and `kosh_fiduciary/build.sh` configure the full dynamic Django app, WhiteNoise static serving, Gunicorn WSGI server, and a free PostgreSQL database:

1. In Render, click **New + → Blueprint** (or **New Web Service**) and connect `vintushtech-code/IA_With_Portal`.
2. Render automatically reads `render.yaml`, builds via `./build.sh` (`collectstatic`, `migrate`, `seed_mvp_data`), and starts `gunicorn config.wsgi:application`.

*(If configuring manually without Blueprint: Root Directory = `kosh_fiduciary`, Build Command = `./build.sh`, Start Command = `gunicorn config.wsgi:application`.)*

---

## One-Line Netlify Deployment

`netlify.toml` and `kosh_fiduciary/build_netlify.py` export all public pages, all 18 client-side calculators, SEBI compliance pages, and a seeded demo Client Portal preview to `netlify_dist/`:

```powershell
python kosh_fiduciary/build_netlify.py; npx netlify-cli deploy --prod --dir=netlify_dist
```

*(Or connect this GitHub repo directly in Netlify—`netlify.toml` configures the build automatically. Note: static Netlify hosting serves the interactive calculators and seeded portal preview; dynamic POST persistence requires a Python/Postgres host such as Render or Railway.)*
