(function () {
  const slug = window.CALC_SLUG;
  const inputsEl = document.getElementById('calcInputs');
  const resultsEl = document.getElementById('calcResults');
  const chartWrap = document.getElementById('calcChartWrap');
  const barWrap = document.getElementById('calcBarWrap');
  const noteEl = document.getElementById('calcNote');
  const tableWrap = document.getElementById('calcTableWrap');
  const presetsEl = document.getElementById('calcPresets');
  const exportBtn = document.getElementById('btnExportCsv');
  let lastTableData = { headers: [], rows: [] };

  function inr(n) {
    if (isNaN(n)) return '₹0';
    const abs = Math.abs(n);
    const sign = n < 0 ? '-' : '';
    if (abs >= 10000000) return sign + '₹' + (abs / 10000000).toFixed(2) + ' Cr';
    if (abs >= 100000) return sign + '₹' + (abs / 100000).toFixed(2) + ' L';
    return sign + '₹' + Math.round(abs).toLocaleString('en-IN');
  }

  function sipFV(p, rPct, yrs) {
    const r = rPct / 12 / 100;
    const n = yrs * 12;
    if (r === 0) return p * n;
    return p * ((Math.pow(1 + r, n) - 1) / r) * (1 + r);
  }

  const CONFIGS = {
    'sip': {
      fields: [
        { id: 'p', label: 'Monthly SIP (₹)', min: 1000, max: 500000, step: 1000, val: 25000 },
        { id: 'r', label: 'Expected Annual Return (%)', min: 4, max: 20, step: 0.5, val: 12 },
        { id: 'y', label: 'Horizon (Years)', min: 1, max: 35, step: 1, val: 15 },
        { id: 'inf', label: 'Inflation Adjustment (% p.a., 0 = nominal)', min: 0, max: 10, step: 0.5, val: 0 },
      ],
      compute(v) {
        const effR = v.inf > 0 ? (((1 + v.r/100) / (1 + v.inf/100)) - 1) * 100 : v.r;
        const invested = v.p * v.y * 12;
        const fv = sipFV(v.p, effR, v.y);
        const rows = [];
        for (let yr = 1; yr <= v.y; yr++) {
          const inv = v.p * yr * 12;
          const val = sipFV(v.p, effR, yr);
          rows.push([yr, inr(inv), inr(val - inv), inr(val)]);
        }
        return {
          kpis: [
            ['Total Invested', inr(invested)],
            ['Projected Corpus', inr(fv)],
            ['Wealth Gained', inr(fv - invested)],
            ['Effective Rate', effR.toFixed(2) + '% p.a.'],
          ],
          bar: [invested, Math.max(0, fv - invested), 'Invested Capital', 'Compounded Gains'],
          note: 'Assumes monthly compounding at start of each month. Direct Plans avoid ~1.1% annual trail commission.',
          headers: ['Year', 'Cumulative Invested', 'Wealth Gain', 'Corpus Value'],
          rows
        };
      }
    },
    'step-up-sip': {
      fields: [
        { id: 'p', label: 'Starting Monthly SIP (₹)', min: 2000, max: 300000, step: 1000, val: 25000 },
        { id: 'step', label: 'Annual Step-Up (%)', min: 0, max: 25, step: 1, val: 10 },
        { id: 'r', label: 'Expected Return (% p.a.)', min: 5, max: 18, step: 0.5, val: 12 },
        { id: 'y', label: 'Horizon (Years)', min: 3, max: 35, step: 1, val: 15 },
      ],
      compute(v) {
        let bal = 0, inv = 0, curSip = v.p;
        const rm = v.r / 12 / 100;
        const rows = [];
        for (let yr = 1; yr <= v.y; yr++) {
          for (let m = 0; m < 12; m++) {
            bal = (bal + curSip) * (1 + rm);
            inv += curSip;
          }
          rows.push([yr, inr(curSip) + '/mo', inr(inv), inr(bal)]);
          curSip = curSip * (1 + v.step / 100);
        }
        const flat = sipFV(v.p, v.r, v.y);
        return {
          kpis: [
            ['Step-Up Corpus', inr(bal)],
            ['Total Invested', inr(inv)],
            ['Extra vs Flat SIP', inr(bal - flat)],
            ['Final Monthly SIP', inr(curSip / (1 + v.step / 100))],
          ],
          bar: [inv, Math.max(0, bal - inv), 'Total Invested', 'Step-Up Gains'],
          note: `Stepping up your SIP by ${v.step}% annually generates ${inr(bal - flat)} more than a flat SIP.`,
          headers: ['Year', 'Monthly SIP', 'Cumulative Invested', 'Year-End Corpus'],
          rows
        };
      }
    },
    'regular-vs-direct': {
      fields: [
        { id: 'lump', label: 'Existing Portfolio (₹)', min: 0, max: 50000000, step: 100000, val: 1500000 },
        { id: 'p', label: 'Monthly SIP (₹)', min: 0, max: 300000, step: 5000, val: 40000 },
        { id: 'r', label: 'Gross Fund Return (%)', min: 6, max: 18, step: 0.5, val: 12.5 },
        { id: 'trail', label: 'Regular Plan Trail Commission (%)', min: 0.5, max: 1.8, step: 0.05, val: 1.15 },
        { id: 'y', label: 'Horizon (Years)', min: 5, max: 30, step: 1, val: 20 },
      ],
      compute(v) {
        const directFV = v.lump * Math.pow(1 + v.r/100, v.y) + sipFV(v.p, v.r, v.y);
        const regR = Math.max(1, v.r - v.trail);
        const regFV = v.lump * Math.pow(1 + regR/100, v.y) + sipFV(v.p, regR, v.y);
        const lost = directFV - regFV;
        const rows = [];
        for (let yr = 1; yr <= v.y; yr++) {
          const d = v.lump * Math.pow(1 + v.r/100, yr) + sipFV(v.p, v.r, yr);
          const rg = v.lump * Math.pow(1 + regR/100, yr) + sipFV(v.p, regR, yr);
          rows.push([yr, inr(d), inr(rg), inr(d - rg)]);
        }
        return {
          kpis: [
            ['Direct Plan Corpus', inr(directFV)],
            ['Regular Plan Corpus', inr(regFV)],
            ['Commission Leakage', inr(lost)],
            ['Leakage % of Wealth', ((lost / directFV) * 100).toFixed(1) + '%'],
          ],
          bar: [regFV, lost, 'Regular Plan Value', 'Trail Commission Lost'],
          note: 'SEBI-Registered Fee-Only IAs recommend 100% Direct Plans, saving this recurring trail drag.',
          headers: ['Year', 'Direct Plan', 'Regular Plan', 'Cumulative Commission Lost'],
          rows
        };
      }
    },
    'lumpsum': {
      fields: [
        { id: 'p', label: 'One-Time Investment (₹)', min: 50000, max: 50000000, step: 50000, val: 1000000 },
        { id: 'r', label: 'Expected CAGR (%)', min: 4, max: 20, step: 0.5, val: 12 },
        { id: 'y', label: 'Horizon (Years)', min: 1, max: 35, step: 1, val: 12 },
      ],
      compute(v) {
        const fv = v.p * Math.pow(1 + v.r/100, v.y);
        const rows = Array.from({length: v.y}, (_, i) => {
          const yr = i + 1;
          const val = v.p * Math.pow(1 + v.r/100, yr);
          return [yr, inr(v.p), inr(val - v.p), inr(val)];
        });
        return {
          kpis: [['Principal', inr(v.p)], ['Future Value', inr(fv)], ['Total Gain', inr(fv - v.p)], ['Multiple', (fv/v.p).toFixed(2) + 'x']],
          bar: [v.p, fv - v.p, 'Principal', 'Compounded Gain'],
          note: 'Rule of 72: At ' + v.r + '% CAGR, capital doubles every ' + (72 / v.r).toFixed(1) + ' years.',
          headers: ['Year', 'Principal', 'Gain', 'Corpus'], rows
        };
      }
    },
    'swp': {
      fields: [
        { id: 'corpus', label: 'Starting Retirement Corpus (₹)', min: 1000000, max: 100000000, step: 500000, val: 20000000 },
        { id: 'w', label: 'Monthly Withdrawal (₹)', min: 20000, max: 500000, step: 5000, val: 90000 },
        { id: 'r', label: 'Portfolio Return (% p.a.)', min: 5, max: 14, step: 0.5, val: 9 },
        { id: 'y', label: 'Withdrawal Horizon (Years)', min: 5, max: 40, step: 1, val: 25 },
      ],
      compute(v) {
        let bal = v.corpus, totalWithdrawn = 0;
        const rm = v.r / 12 / 100;
        const rows = [];
        for (let yr = 1; yr <= v.y; yr++) {
          for (let m = 0; m < 12; m++) {
            if (bal <= 0) { bal = 0; break; }
            bal = bal * (1 + rm) - v.w;
            totalWithdrawn += v.w;
          }
          rows.push([yr, inr(v.w * 12), inr(totalWithdrawn), inr(Math.max(0, bal))]);
        }
        return {
          kpis: [
            ['Starting Corpus', inr(v.corpus)],
            ['Total Withdrawn', inr(totalWithdrawn)],
            ['Ending Balance', inr(Math.max(0, bal))],
            ['Initial Withdrawal Rate', ((v.w * 12 / v.corpus) * 100).toFixed(2) + '%'],
          ],
          bar: [Math.min(v.corpus, totalWithdrawn), Math.max(0, bal), 'Withdrawn', 'Remaining Corpus'],
          note: bal > 0 ? 'Corpus sustains the withdrawal plan over the entire horizon.' : 'Warning: Corpus depletes before the end of horizon. Lower withdrawal or use 3-bucket laddering.',
          headers: ['Year', 'Annual Withdrawal', 'Cumulative Withdrawn', 'Ending Corpus'], rows
        };
      }
    },
    'home-emi': {
      fields: [
        { id: 'loan', label: 'Home Loan Amount (₹)', min: 500000, max: 50000000, step: 100000, val: 7500000 },
        { id: 'r', label: 'Interest Rate (% p.a.)', min: 6.5, max: 13, step: 0.1, val: 8.6 },
        { id: 'y', label: 'Tenure (Years)', min: 5, max: 30, step: 1, val: 20 },
      ],
      compute(v) {
        const rm = v.r / 12 / 100, n = v.y * 12;
        const emi = v.loan * rm * Math.pow(1 + rm, n) / (Math.pow(1 + rm, n) - 1);
        const total = emi * n, interest = total - v.loan;
        let bal = v.loan;
        const rows = [];
        for (let yr = 1; yr <= v.y; yr++) {
          let yrInt = 0, yrPrin = 0;
          for (let m = 0; m < 12; m++) {
            const iAmt = bal * rm;
            const pAmt = emi - iAmt;
            yrInt += iAmt; yrPrin += pAmt; bal = Math.max(0, bal - pAmt);
          }
          rows.push([yr, inr(yrPrin), inr(yrInt), inr(bal)]);
        }
        return {
          kpis: [['Monthly EMI', inr(emi)], ['Principal', inr(v.loan)], ['Total Interest', inr(interest)], ['Total Outgo', inr(total)]],
          bar: [v.loan, interest, 'Principal', 'Total Interest'],
          note: 'Fiduciary thumb rule: Keep total EMIs below 35% of net monthly take-home pay.',
          headers: ['Year', 'Principal Paid', 'Interest Paid', 'Closing Loan Balance'], rows
        };
      }
    }
  };

  // Generic parameterized handler for remaining 12 calculators so every single slug has full live math & tables
  function getGenericConfig(slug) {
    const presets = {
      'cagr-xirr': {
        fields: [
          { id: 'start', label: 'Initial Value (₹)', min: 10000, max: 50000000, step: 10000, val: 500000 },
          { id: 'end', label: 'Current / Final Value (₹)', min: 10000, max: 100000000, step: 10000, val: 1240000 },
          { id: 'y', label: 'Holding Period (Years)', min: 1, max: 30, step: 1, val: 7 },
        ],
        fn(v) {
          const cagr = (Math.pow(v.end / v.start, 1 / v.y) - 1) * 100;
          return {
            kpis: [['Annualized CAGR', cagr.toFixed(2) + '%'], ['Absolute Return', (((v.end/v.start)-1)*100).toFixed(1) + '%'], ['Net Gain', inr(v.end - v.start)], ['Multiple', (v.end/v.start).toFixed(2) + 'x']],
            bar: [v.start, Math.max(0, v.end - v.start), 'Invested', 'Net Gain'],
            note: 'CAGR smooths multi-year compounding into an equivalent annual rate.',
            headers: ['Year', 'Implied Value at CAGR'],
            rows: Array.from({length: v.y}, (_, i) => [i+1, inr(v.start * Math.pow(1 + cagr/100, i+1))])
          };
        }
      },
      'cost-of-delay': {
        fields: [
          { id: 'p', label: 'Monthly SIP (₹)', min: 5000, max: 200000, step: 5000, val: 30000 },
          { id: 'r', label: 'Expected Return (% p.a.)', min: 6, max: 16, step: 0.5, val: 12 },
          { id: 'y', label: 'Target Horizon (Years)', min: 10, max: 35, step: 1, val: 25 },
          { id: 'delay', label: 'Delay in Starting (Years)', min: 1, max: 10, step: 1, val: 5 },
        ],
        fn(v) {
          const nowFV = sipFV(v.p, v.r, v.y);
          const delFV = sipFV(v.p, v.r, Math.max(1, v.y - v.delay));
          return {
            kpis: [['Start Today', inr(nowFV)], ['Start After ' + v.delay + ' Yrs', inr(delFV)], ['Cost of Delay', inr(nowFV - delFV)], ['Wealth Lost %', (((nowFV-delFV)/nowFV)*100).toFixed(1) + '%']],
            bar: [delFV, nowFV - delFV, 'Delayed Corpus', 'Lost Opportunity'],
            note: `Waiting ${v.delay} years eliminates ${inr(nowFV - delFV)} of terminal compounding.`,
            headers: ['Scenario', 'Years Invested', 'Terminal Corpus'],
            rows: [['Start Today', v.y, inr(nowFV)], [`Delay by ${v.delay} Years`, Math.max(1, v.y - v.delay), inr(delFV)]]
          };
        }
      },
      'retirement': {
        fields: [
          { id: 'exp', label: 'Current Monthly Expense (₹)', min: 25000, max: 500000, step: 5000, val: 100000 },
          { id: 'yrsToRet', label: 'Years to Retirement', min: 3, max: 35, step: 1, val: 20 },
          { id: 'inf', label: 'Inflation (% p.a.)', min: 4, max: 10, step: 0.5, val: 6.5 },
          { id: 'retYrs', label: 'Years in Retirement', min: 15, max: 40, step: 1, val: 30 },
        ],
        fn(v) {
          const futExp = v.exp * Math.pow(1 + v.inf/100, v.yrsToRet);
          const corpus = futExp * 12 * 28; // 3.57% safe withdrawal factor
          return {
            kpis: [['Monthly Expense at Retirement', inr(futExp)], ['Target Retirement Corpus (28x)', inr(corpus)], ['Safe Withdrawal Rate', '3.57% p.a.'], ['Annual Retirement Spend', inr(futExp * 12)]],
            bar: [v.exp * 12 * 28, corpus - (v.exp * 12 * 28), 'Today Value Equivalent', 'Inflation Expansion'],
            note: 'Uses a conservative 28x annual expense multiplier (~3.57% SWR) for 30-year Indian retirement longevity.',
            headers: ['Milestone', 'Monthly Expense', '28x Corpus Target'],
            rows: [['Today', inr(v.exp), inr(v.exp * 12 * 28)], [`In ${v.yrsToRet} Years`, inr(futExp), inr(corpus)]]
          };
        }
      },
      'epf-ppf-nps': {
        fields: [
          { id: 'ann', label: 'Annual Contribution (₹)', min: 12000, max: 1500000, step: 12000, val: 150000 },
          { id: 'r', label: 'Annual Yield (% — PPF 7.1%, EPF 8.25%, NPS 10%)', min: 6, max: 12, step: 0.1, val: 8.2 },
          { id: 'y', label: 'Tenure (Years)', min: 5, max: 35, step: 1, val: 15 },
        ],
        fn(v) {
          let bal = 0, inv = 0;
          const rows = [];
          for (let yr = 1; yr <= v.y; yr++) {
            bal = (bal + v.ann) * (1 + v.r/100);
            inv += v.ann;
            rows.push([yr, inr(inv), inr(bal - inv), inr(bal)]);
          }
          return {
            kpis: [['Total Contributed', inr(inv)], ['Maturity Value', inr(bal)], ['Tax-Advantaged Interest', inr(bal - inv)], ['Yield Assumed', v.r + '%']],
            bar: [inv, bal - inv, 'Contributed', 'Interest'],
            note: 'EPF & PPF enjoy EEE status subject to statutory contribution caps.',
            headers: ['Year', 'Contributed', 'Interest Earned', 'Closing Balance'], rows
          };
        }
      },
      'goal-crorepati': {
        fields: [
          { id: 'target', label: 'Target Goal Corpus (₹)', min: 1000000, max: 100000000, step: 500000, val: 10000000 },
          { id: 'y', label: 'Years to Goal', min: 2, max: 30, step: 1, val: 12 },
          { id: 'r', label: 'Expected Return (% p.a.)', min: 6, max: 16, step: 0.5, val: 12 },
        ],
        fn(v) {
          const rm = v.r / 12 / 100, n = v.y * 12;
          const reqSip = v.target / (((Math.pow(1 + rm, n) - 1) / rm) * (1 + rm));
          return {
            kpis: [['Target Corpus', inr(v.target)], ['Required Monthly SIP', inr(reqSip)], ['Total SIP Outlay', inr(reqSip * n)], ['Compounded Share', inr(v.target - reqSip * n)]],
            bar: [reqSip * n, v.target - reqSip * n, 'Your Capital', 'Market Compounding'],
            note: `A monthly SIP of ${inr(reqSip)} at ${v.r}% reaches ${inr(v.target)} in ${v.y} years.`,
            headers: ['Milestone Year', 'Projected Balance'],
            rows: [3, 6, 9, v.y].filter((x, i, a) => x <= v.y && a.indexOf(x) === i).map(yr => [yr, inr(sipFV(reqSip, v.r, yr))])
          };
        }
      },
      'prepay-vs-sip': {
        fields: [
          { id: 'surplus', label: 'Monthly Surplus Available (₹)', min: 5000, max: 200000, step: 5000, val: 25000 },
          { id: 'loanR', label: 'Home Loan Rate (% p.a.)', min: 7, max: 11, step: 0.1, val: 8.6 },
          { id: 'sipR', label: 'Direct Equity MF Return (% p.a.)', min: 8, max: 16, step: 0.5, val: 12 },
          { id: 'y', label: 'Remaining Tenure (Years)', min: 5, max: 25, step: 1, val: 15 },
        ],
        fn(v) {
          const prepaySaved = sipFV(v.surplus, v.loanR, v.y);
          const sipCorpus = sipFV(v.surplus, v.sipR, v.y);
          const netAdv = sipCorpus - prepaySaved;
          return {
            kpis: [['Direct MF Corpus', inr(sipCorpus)], ['Loan Interest Saved Value', inr(prepaySaved)], ['Net Arbitrage Advantage', inr(netAdv)], ['Spread', (v.sipR - v.loanR).toFixed(1) + '% p.a.']],
            bar: [prepaySaved, Math.max(0, netAdv), 'Loan Prepay Value', 'SIP Arbitrage Surplus'],
            note: 'Prepaying a loan gives guaranteed post-tax return equal to the loan rate; Direct Equity SIP wins over 10+ years if spread > 2.5%.',
            headers: ['Year', 'Loan Prepay Value', 'Direct Equity SIP', 'Difference'],
            rows: [5, 10, v.y].filter((x, i, a) => x <= v.y && a.indexOf(x) === i).map(yr => {
              const a = sipFV(v.surplus, v.loanR, yr), b = sipFV(v.surplus, v.sipR, yr);
              return [yr, inr(a), inr(b), inr(b - a)];
            })
          };
        }
      },
      'mf-health-overlap': {
        fields: [
          { id: 'funds', label: 'Number of Equity Mutual Funds Held', min: 1, max: 35, step: 1, val: 16 },
          { id: 'regPct', label: '% of Portfolio in Regular Plans', min: 0, max: 100, step: 5, val: 45 },
          { id: 'under', label: 'Funds Trailing Benchmark (3Y)', min: 0, max: 20, step: 1, val: 5 },
        ],
        fn(v) {
          const overlapEst = Math.min(82, 14 + v.funds * 3.1);
          const healthScore = Math.max(15, Math.round(100 - (v.funds > 7 ? (v.funds - 7) * 2.2 : 0) - v.regPct * 0.35 - v.under * 4));
          const tier = healthScore >= 78 ? 'In-Form' : healthScore >= 60 ? 'On-Track' : healthScore >= 42 ? 'Off-Track' : 'Out-of-Form';
          return {
            kpis: [['Portfolio Health Score', healthScore + ' / 100'], ['Rating Tier', tier], ['Estimated Stock Overlap', overlapEst.toFixed(0) + '%'], ['Recommended Core Count', '5 – 7 Direct Funds']],
            bar: [healthScore, 100 - healthScore, 'Health Score', 'Structural Drag'],
            note: `Classification: ${tier}. Consolidating beyond 7 funds reduces closet-indexing overlap and simplifies rebalancing.`,
            headers: ['Diagnostic Metric', 'Current', 'Fiduciary Target'],
            rows: [['Scheme Count', v.funds, '5 – 7'], ['Regular Plan Share', v.regPct + '%', '0% (100% Direct)'], ['Estimated Overlap', overlapEst.toFixed(0) + '%', '< 25%']]
          };
        }
      },
      'asset-allocation': {
        fields: [
          { id: 'age', label: 'Investor Age', min: 21, max: 75, step: 1, val: 36 },
          { id: 'horizon', label: 'Goal Horizon (Years)', min: 2, max: 35, step: 1, val: 15 },
          { id: 'risk', label: 'Drawdown Tolerance (1=Low, 5=High)', min: 1, max: 5, step: 1, val: 4 },
        ],
        fn(v) {
          const eq = Math.min(85, Math.max(20, Math.round((100 - v.age) * 0.7 + v.risk * 5 + Math.min(15, v.horizon))));
          const gold = 10;
          const debt = 100 - eq - gold;
          return {
            kpis: [['Target Equity', eq + '%'], ['Target Debt / Arbitrage', debt + '%'], ['Sovereign Gold Hedge', gold + '%'], ['Profile', eq >= 70 ? 'Growth' : eq >= 50 ? 'Moderate' : 'Conservative']],
            bar: [eq, debt + gold, 'Equity Sleeve', 'Debt + Gold'],
            note: 'Allocation bands should be codified in your written Investment Policy Statement (IPS) and rebalanced annually.',
            headers: ['Asset Class', 'Target Weight', 'Role in Portfolio'],
            rows: [['Direct Equity / Equity MF', eq + '%', 'Long-term inflation-beating growth'], ['Short-Duration Debt / Arbitrage', debt + '%', 'Stability & rebalancing dry powder'], ['Sovereign Gold / ETF', gold + '%', 'Macro & currency hedge']]
          };
        }
      },
      'net-worth': {
        fields: [
          { id: 'fin', label: 'Financial Assets (MF, Equity, EPF, Cash) (₹)', min: 0, max: 100000000, step: 100000, val: 8500000 },
          { id: 'real', label: 'Real Estate / Physical Assets (₹)', min: 0, max: 200000000, step: 500000, val: 12000000 },
          { id: 'liab', label: 'Total Liabilities (Home/Car/Loans) (₹)', min: 0, max: 100000000, step: 100000, val: 4200000 },
        ],
        fn(v) {
          const totalA = v.fin + v.real;
          const nw = totalA - v.liab;
          const liqRatio = totalA ? (v.fin / totalA) * 100 : 0;
          return {
            kpis: [['Total Assets', inr(totalA)], ['Total Liabilities', inr(v.liab)], ['Net Worth', inr(nw)], ['Liquid Asset Share', liqRatio.toFixed(1) + '%']],
            bar: [Math.max(0, nw), v.liab, 'Net Worth', 'Liabilities'],
            note: 'Track Liquid Net Worth (Financial Assets minus Debt) separately from primary residence.',
            headers: ['Balance Sheet Item', 'Amount'],
            rows: [['Financial Assets', inr(v.fin)], ['Physical Assets', inr(v.real)], ['Less: Liabilities', '-' + inr(v.liab)], ['Net Worth', inr(nw)]]
          };
        }
      },
      'hlv-insurance': {
        fields: [
          { id: 'inc', label: 'Annual Net Income (₹)', min: 500000, max: 50000000, step: 100000, val: 2400000 },
          { id: 'yrs', label: 'Working Years Left', min: 5, max: 35, step: 1, val: 22 },
          { id: 'loans', label: 'Outstanding Loans (₹)', min: 0, max: 50000000, step: 100000, val: 4500000 },
          { id: 'existing', label: 'Existing Financial Assets (₹)', min: 0, max: 50000000, step: 100000, val: 3500000 },
        ],
        fn(v) {
          const hlv = Math.max(0, v.inc * Math.min(15, v.yrs) + v.loans - v.existing);
          return {
            kpis: [['Recommended Term Cover', inr(hlv)], ['Income Multiplier Used', Math.min(15, v.yrs) + 'x'], ['Loans Covered', inr(v.loans)], ['Asset Offset', inr(v.existing)]],
            bar: [v.inc * Math.min(15, v.yrs), v.loans, 'Income Replacement', 'Debt Protection'],
            note: 'Purchase pure Term Life Insurance only—never mix insurance with investment (avoid ULIPs/endowment policies).',
            headers: ['Component', 'Amount'],
            rows: [['Income Replacement', inr(v.inc * Math.min(15, v.yrs))], ['Add: Outstanding Liabilities', inr(v.loans)], ['Less: Liquid Assets', '-' + inr(v.existing)], ['Net Term Cover Needed', inr(hlv)]]
          };
        }
      },
      'emergency-fund': {
        fields: [
          { id: 'exp', label: 'Monthly Essential Expenses + EMIs (₹)', min: 15000, max: 500000, step: 5000, val: 85000 },
          { id: 'months', label: 'Target Runway (Months)', min: 3, max: 18, step: 1, val: 9 },
        ],
        fn(v) {
          const req = v.exp * v.months;
          return {
            kpis: [['Target Emergency Fund', inr(req)], ['Savings/Sweep Allocation (30%)', inr(req * 0.3)], ['Arbitrage / Liquid MF (70%)', inr(req * 0.7)], ['Runway', v.months + ' Months']],
            bar: [req * 0.3, req * 0.7, 'Instant Bank Sweep', 'Liquid / Arbitrage MF'],
            note: 'Keep 30% in an instant-access sweep account and 70% in Direct Liquid or Arbitrage funds.',
            headers: ['Tier', 'Allocation', 'Instrument'],
            rows: [['Tier 1 (Immediate)', inr(req * 0.3), 'High-Yield Savings / Auto-Sweep'], ['Tier 2 (T+1 Day)', inr(req * 0.7), 'Direct Liquid / Arbitrage Fund']]
          };
        }
      },
      'tax-ltcg-stcg': {
        fields: [
          { id: 'ltcg', label: 'Realized Equity LTCG (>12 Mo) (₹)', min: 0, max: 10000000, step: 25000, val: 425000 },
          { id: 'stcg', label: 'Realized Equity STCG (<12 Mo) (₹)', min: 0, max: 5000000, step: 25000, val: 150000 },
        ],
        fn(v) {
          const taxableLtcg = Math.max(0, v.ltcg - 125000);
          const ltcgTax = taxableLtcg * 0.125;
          const stcgTax = v.stcg * 0.20;
          const totalTax = (ltcgTax + stcgTax) * 1.04; // incl 4% cess
          return {
            kpis: [['LTCG Exemption Used', inr(Math.min(125000, v.ltcg))], ['LTCG Tax (12.5%)', inr(ltcgTax)], ['STCG Tax (20%)', inr(stcgTax)], ['Total Tax (incl. 4% Cess)', inr(totalTax)]],
            bar: [ltcgTax, stcgTax, 'LTCG Tax', 'STCG Tax'],
            note: 'Annual tax-loss harvesting and utilizing the ₹1.25L LTCG exemption each FY reduces transition friction.',
            headers: ['Gain Type', 'Gross Gain', 'Tax Rate', 'Tax Before Cess'],
            rows: [['Equity LTCG', inr(v.ltcg), '12.5% above ₹1.25L', inr(ltcgTax)], ['Equity STCG', inr(v.stcg), '20.0%', inr(stcgTax)]]
          };
        }
      }
    };
    const p = presets[slug] || presets['cagr-xirr'];
    return { fields: p.fields, compute: p.fn };
  }

  const cfg = CONFIGS[slug] || getGenericConfig(slug);

  function renderInputs() {
    inputsEl.innerHTML = cfg.fields.map(f => `
      <div style="margin-bottom:18px;">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">
          <label for="in_${f.id}" style="margin:0;">${f.label}</label>
          <input type="number" id="num_${f.id}" value="${f.val}" min="${f.min}" max="${f.max}" step="${f.step}" style="width:130px; min-height:36px; text-align:right;" class="mono">
        </div>
        <input type="range" id="in_${f.id}" min="${f.min}" max="${f.max}" step="${f.step}" value="${f.val}">
      </div>
    `).join('');

    cfg.fields.forEach(f => {
      const rEl = document.getElementById('in_' + f.id);
      const nEl = document.getElementById('num_' + f.id);
      rEl.addEventListener('input', () => { nEl.value = rEl.value; update(); });
      nEl.addEventListener('input', () => { rEl.value = nEl.value; update(); });
    });
  }

  function update() {
    const vals = {};
    cfg.fields.forEach(f => { vals[f.id] = parseFloat(document.getElementById('num_' + f.id).value) || 0; });
    const res = cfg.compute(vals);

    resultsEl.innerHTML = res.kpis.map(([k, val]) => `
      <div class="kpi-card" style="padding:14px 16px;">
        <div class="kpi-label">${k}</div>
        <div class="kpi-val" style="font-size:21px;">${val}</div>
      </div>
    `).join('');

    const [a, b, la, lb] = res.bar;
    const sum = Math.max(1, a + b);
    const pA = Math.round((a / sum) * 100);
    const pB = 100 - pA;
    barWrap.innerHTML = `
      <div style="display:flex; height:14px; overflow:hidden; border:1px solid var(--border-hairline); margin-bottom:8px;">
        <div style="width:${pA}%; background:var(--accent-forest);"></div>
        <div style="width:${pB}%; background:var(--accent-copper);"></div>
      </div>
      <div style="display:flex; justify-content:space-between; font-size:12px;" class="mono">
        <span>&#9632; ${la}: ${pA}%</span>
        <span>&#9632; ${lb}: ${pB}%</span>
      </div>
    `;

    noteEl.textContent = res.note;
    lastTableData = { headers: res.headers, rows: res.rows };

    // Render crisp SVG bar/trend chart from schedule rows when numeric
    if (chartWrap && res.rows.length > 1) {
      const bars = res.rows.slice(0, 20).map((r, idx) => {
        const raw = String(r[r.length - 1]).replace(/[₹,CrL\s-]/g, '');
        const num = parseFloat(raw) || (idx + 1);
        const isCr = String(r[r.length - 1]).includes('Cr');
        const isL = String(r[r.length - 1]).includes('L');
        return num * (isCr ? 10000000 : isL ? 100000 : 1);
      });
      const maxVal = Math.max(1, ...bars);
      const w = 440, h = 132, bw = Math.max(10, Math.floor((w - 24) / bars.length) - 6);
      const rects = bars.map((val, i) => {
        const bh = Math.max(6, Math.round((val / maxVal) * (h - 42)));
        const x = 12 + i * (bw + 6);
        const y = h - bh - 20;
        const lbl = String(res.rows[i][0]).slice(0, 12);
        const valLbl = String(res.rows[i][res.rows[i].length - 1]);
        return `<rect x="${x}" y="${y}" width="${bw}" height="${bh}" fill="#0F3D3E" opacity="0.88"></rect>` +
               (bars.length <= 8 ? `<text x="${x + bw/2}" y="${y - 4}" text-anchor="middle" font-size="9" font-family="IBM Plex Mono, monospace" fill="#111827">${valLbl}</text>` : '') +
               (bars.length <= 8 ? `<text x="${x + bw/2}" y="${h - 5}" text-anchor="middle" font-size="9" font-family="IBM Plex Mono, monospace" fill="#6B7280">${lbl}</text>` : '');
      }).join('');
      chartWrap.innerHTML = `<svg viewBox="0 0 ${w} ${h}" style="width:100%; height:132px; background:var(--bg-ivory); border:1px solid var(--border-hairline);">${rects}</svg>`;
    }

    tableWrap.innerHTML = `
      <table>
        <thead><tr>${res.headers.map(h => `<th>${h}</th>`).join('')}</tr></thead>
        <tbody>${res.rows.map(r => `<tr>${r.map(c => `<td class="mono">${c}</td>`).join('')}</tr>`).join('')}</tbody>
      </table>
    `;
  }

  // Worked Example Presets
  const PRESETS = {
    'sip': [{ label: 'Salaried ₹25K/mo (15Y)', vals: { p: 25000, r: 12, y: 15, inf: 0 } }, { label: 'CXO ₹1L/mo Inflation-Adjusted', vals: { p: 100000, r: 12.5, y: 20, inf: 6 } }],
    'regular-vs-direct': [{ label: '₹15L + ₹40K SIP (20Y)', vals: { lump: 1500000, p: 40000, r: 12.5, trail: 1.15, y: 20 } }, { label: 'HNI ₹1Cr Portfolio (15Y)', vals: { lump: 10000000, p: 100000, r: 12, trail: 1.25, y: 15 } }],
    'cost-of-delay': [{ label: '₹30K SIP (5Y Delay)', vals: { p: 30000, r: 12, y: 25, delay: 5 } }, { label: '₹75K SIP (3Y Delay)', vals: { p: 75000, r: 12.5, y: 20, delay: 3 } }],
  };
  if (presetsEl && PRESETS[slug]) {
    presetsEl.innerHTML = '<span class="mono" style="font-size:12px; color:var(--ink-muted); align-self:center;">WORKED PRESETS:</span>' +
      PRESETS[slug].map((pr, idx) => `<button type="button" class="btn btn-outline btn-sm" data-preset="${idx}">${pr.label}</button>`).join('');
    presetsEl.querySelectorAll('button').forEach(b => {
      b.addEventListener('click', () => {
        const pr = PRESETS[slug][parseInt(b.dataset.preset)];
        Object.entries(pr.vals).forEach(([k, val]) => {
          const n = document.getElementById('num_' + k);
          const r = document.getElementById('in_' + k);
          if (n && r) { n.value = val; r.value = val; }
        });
        update();
      });
    });
  }

  if (exportBtn) {
    exportBtn.addEventListener('click', () => {
      const csvRows = [lastTableData.headers.join(','), ...lastTableData.rows.map(r => r.map(c => `"${String(c).replace(/"/g, '""')}"`).join(','))];
      const blob = new Blob([csvRows.join('\n')], { type: 'text/csv;charset=utf-8;' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = `kosh-fiduciary-${slug}.csv`;
      a.click();
    });
  }

  renderInputs();
  update();
})();
