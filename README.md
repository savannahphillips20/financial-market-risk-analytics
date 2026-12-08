[README-2.md](https://github.com/user-attachments/files/36054871/README-2.md)
# Financial Risk & Market Risk Portfolio | SECC Case Study + Multi-Asset Risk Lab

**Independent educational portfolio project — Savannah Phillips (Howard University, Economics)**  
**Status:** AI-assisted model and research draft; review, reproduce and verify before presenting as personal work. Not affiliated with or commissioned by SECC.

## Market risk lab — start here
This separate educational module models a hypothetical $1 million portfolio: $400,000 equity, $600,000 fixed income (rate DV01 $270/bp and credit CS01 $200/bp). All factor observations are synthetic, not historical market data. The experiment uses a fixed random seed, 500 training observations, 500 holdout observations and 100,000 Gaussian Monte Carlo draws calibrated to the training sample. A synthetic volatility shock multiplies daily factors by 2.5 on days 751–810. This is a controlled model demonstration, not empirical validation.

![Market risk dashboard](outputs/portfolio_dashboard.png)

| Daily loss metric | Empirical training sample | Gaussian Monte Carlo |
|---|---:|---:|
| 95% VaR | $8,379 | $8,942 |
| 95% ES | $11,026 | $11,175 |
| 99% VaR | $13,145 | $12,637 |
| 99% ES | $14,737 | $14,360 |

Rolling 250-day empirical 99% VaR produced 8 exceptions over 500 holdout days (1.6% vs a nominal 1%). This is a diagnostic, not a statistically established failure. The joint hypothetical adverse scenario produces a $184,000 loss (18.4% of assumed market value). These results motivate review of concentration, tail risk and regime sensitivity. No actual historical crisis replay is claimed. Linear exposure, Gaussian tails, fixed sensitivities and synthetic inputs limit realism. The standalone Excel file covers the original SECC and duration exercise; the new portfolio module is Python-only.

Run `python src/portfolio_risk.py` to reproduce the dashboard and CSV tables. See [executive risk memo](RISK_MEMO.md) for implications and [interview guide](INTERVIEW_GUIDE.md) for preparation.

## Research question
How vulnerable is a community nonprofit to contribution shocks and expense inflation, and how can scenario-based risk monitoring inform financial planning?

## Executive summary
Using public Form 990 financial extracts, the model anchors on FY ending June 2025. Revenue was $384,698, expenses $609,048, and net assets $263,373. Contributions accounted for 92.5% of revenue. The annual deficit was $224,350 (58.3% of revenue). Revenue fell 27.9% and expenses rose 5.8% relative to FY2024. Net assets fell 46.0%. A contribution-category concentration measure does not identify individual donor exposures.

| Scenario | FY2026 net assets proxy | FY2028 net assets proxy | First negative year |
|---|---:|---:|---|
| Upside | $161,704 | $372,050 | None in horizon |
| Baseline | $39,940 | -$402,496 | FY2027 |
| Adverse | -$53,733 | -$943,196 | FY2026 |

![Scenario paths](outputs/scenario_paths.png)

## Data and methodology
Source: [ProPublica Nonprofit Explorer — SECC, EIN 36-2226282](https://projects.propublica.org/nonprofits/organizations/362226282), IRS Form 990 extracts accessed December 8, 2026. Fiscal years are labeled by June ending year, not tax-form start year. FY2023 is omitted because no extract was available in the retrieved listing. FY2025 filing date: June 16, 2026. Historical figures are public; all forward assumptions are illustrative, not SECC guidance. No actual FY2026 results are included.

Model contributions, program revenue and residual other revenue separately; apply annual growth assumptions compounded each year. Expenses grow separately. Surplus = revenue minus expense; ending net assets proxy = prior net assets plus surplus. This is a simplified accrual roll-forward, not a cash forecast or full balance sheet. The observed net asset decrease FY2024–25 reconciles to the reported deficit.

| Scenario | Contributions | Program revenue | Other revenue | Expenses |
|---|---:|---:|---:|---:|
| Upside | +20% | +10% | 0% | -8% |
| Baseline | +5% | +5% | 0% | +3% |
| Adverse | -15% | -10% | -5% | +6% |

Assumptions are intentionally distinct judgment-based stresses, not fitted estimates or probabilities. The upside tests a funding recovery with cost reductions; baseline tests modest revenue recovery with inflation; adverse tests simultaneous funding pressure and higher costs. Forecast years 2026–28 are a retrospective-as-of-FY2025 exercise.

## Reverse stress and risk monitoring
At unchanged revenue and expenses, the one-year net asset proxy is $39,023. With other revenue fixed and expenses up 3%, a contribution decline greater than approximately 5.83% would push the proxy below zero. Formula: (expenses × 1.03 − other revenue − program revenue − opening net assets) / contributions − 1.
A zero net assets proxy is a diagnostic threshold, not a prediction of insolvency.

![Sensitivity](outputs/sensitivity_heatmap.png)

| Risk | Indicator | Illustrative trigger | Potential mitigation |
|---|---|---|---|
| Revenue concentration | Contribution share | Above 85% | Diversify revenue sources; track renewal dates |
| Operating pressure | Surplus margin | Below 0% | Review spending and funding pipeline monthly |
| Balance-sheet pressure | Net assets proxy | Below zero | Escalate to leadership; build a cash forecast |
| Model risk | Actual vs. scenario assumptions | Material unexplained deviation | Refresh inputs, reconcile data and review formulas |
| Liquidity risk | Unrestricted cash and obligations | Not measurable here | Obtain cash-flow schedules and restriction details |

The triggers are proposed educational thresholds, not existing SECC policy. Net assets include potentially restricted/noncash items and are not usable cash. Negative projections imply a financing gap or need for management action, not continued operations without intervention. Donor-level data, debt maturity, cash timing, restrictions and management responses are unavailable. No statistical confidence intervals or forecast probabilities are claimed.

## Market risk extension: hypothetical fixed-income portfolio
A separate $1 million synthetic bond portfolio with modified duration of 4.5 years illustrates market risk concepts; it is not an SECC asset or a JPMorgan portfolio. DV01 magnitude = market value × modified duration / 10,000 = $450 per basis point. A parallel +100 bp shock implies approximately -$45,000 P&L; +200 bp implies -$90,000. First-order approximation ignores convexity, credit spread changes, yield curve shape and liquidity. No VaR is estimated because there is no calibrated return distribution or historical portfolio series.

![Market risk](outputs/market_risk.png)

## Reproduce
Open `SECC_Risk_Model.xlsx` for an editable formula-based model, or run:
```bash
python -m pip install -r requirements.txt
python src/risk_model.py
```
The script regenerates forecast and sensitivity CSVs, market-risk results, and figures. Built-in assertions check the FY2025 revenue reconciliation, deficit, roll-forward and DV01. Excel scenario inputs are editable; the Python model uses `data/scenarios.csv` independently. Synchronize them if changing assumptions.

## Repository map
- `data/`: historical data with source URL and scenario assumptions
- `src/risk_model.py`: reproducible Python model
- `outputs/`: tables and charts
- `SECC_Risk_Model.xlsx`: formula-based Excel workbook
- `INTERVIEW_GUIDE.md`: learning and verification checklist

## Attribution
This is an AI-assisted educational draft prepared for Savannah Phillips. AI helped produce the model, code, documentation and initial interpretation. Review the source, rerun the analysis, test assumptions and be prepared to explain the work before using it as a portfolio submission.
