"""Reproducible educational case study. Run from repository root: python src/risk_model.py."""
from pathlib import Path
import csv
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)
def read(name):
    with (ROOT / "data" / name).open() as f:
        return list(csv.DictReader(f))
def write(name, rows):
    with (OUT / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

historical = read("historical_financials.csv")
last = historical[-1]
r, e, n, c, pr = [float(last[k]) for k in ("revenue_usd","expenses_usd","net_assets_usd","contributions_usd","program_revenue_usd")]
other = r-c-pr
assert r == c+pr+other
assert r-e == -224350
forecast = []
for s in read("scenarios.csv"):
    contrib, program, misc, expense, assets = c,pr,other,e,n
    for year in range(2026,2029):
        contrib *= 1+float(s["annual_contribution_growth"])
        program *= 1+float(s["annual_program_growth"])
        misc *= 1+float(s["annual_other_growth"])
        expense *= 1+float(s["annual_expense_growth"])
        revenue = contrib+program+misc
        surplus = revenue-expense
        assets += surplus
        forecast.append(dict(scenario=s["scenario"], fiscal_year=year,
            contributions=round(contrib,2),program=round(program,2),other=round(misc,2),
            revenue=round(revenue,2),expenses=round(expense,2),surplus=round(surplus,2),
            margin=round(surplus/revenue,6),ending_net_assets_proxy=round(assets,2),
            contribution_share=round(contrib/revenue,6),net_asset_breach=assets<0))
write("forecast.csv",forecast)

# One-year sensitivity from FY2025 actuals; other revenues held flat.
sensitivity=[]
for shock in [-.30,-.20,-.10,0,.10,.20,.30]:
    for inflation in [0,.03,.06,.10]:
        surplus = c*(1+shock)+pr+other-e*(1+inflation)
        sensitivity.append(dict(contribution_shock=shock,expense_growth=inflation,
            surplus=round(surplus,2),ending_net_assets_proxy=round(n+surplus,2)))
write("sensitivity.csv",sensitivity)

# Illustrative market risk extension; not SECC holdings. Parallel yield shocks.
# First-order duration approximation: delta P = -market value * modified duration * delta yield.
# Hypothetical $1m bond portfolio, modified duration 4.5 years.
value, duration = 1_000_000, 4.5
market=[]
for bp in [-200,-100,-25,0,25,100,200]:
    pnl=-value*duration*bp/10000
    market.append(dict(rate_shock_bp=bp,estimated_pnl_usd=pnl,portfolio_value_usd=value+pnl))
write("hypothetical_market_risk.csv",market)
assert value*duration/10000 == 450
assert market[-1]["estimated_pnl_usd"] == -90000
assert len(forecast)==9
for s in set(x["scenario"] for x in forecast):
    subset=[x for x in forecast if x["scenario"]==s]
    for i,x in enumerate(subset):
        prior=n if i==0 else subset[i-1]["ending_net_assets_proxy"]
        assert abs(prior+x["surplus"]-x["ending_net_assets_proxy"])<.02

plt.figure(figsize=(8,4.5))
for s in ["Upside","Baseline","Adverse"]:
    subset=[x for x in forecast if x["scenario"]==s]
    plt.plot([2025]+[x["fiscal_year"] for x in subset],[n/1000]+[x["ending_net_assets_proxy"]/1000 for x in subset],marker="o",label=s)
plt.axhline(0,linewidth=1,linestyle="--",color="gray")
plt.xticks([2025,2026,2027,2028])
plt.ylabel("Net assets proxy ($ thousands)")
plt.title("SECC | Illustrative stress scenarios")
plt.legend();plt.tight_layout();plt.savefig(OUT/"scenario_paths.png",dpi=180);plt.close()
plt.figure(figsize=(8,4.5))
shocks=[-.30,-.20,-.10,0,.10,.20,.30]
inflations=[0,.03,.06,.10]
matrix=np.array([[next(x["ending_net_assets_proxy"] for x in sensitivity if x["contribution_shock"]==s and x["expense_growth"]==i)/1000 for i in inflations] for s in shocks])
plt.imshow(matrix,aspect="auto",cmap="RdYlGn",vmin=-max(abs(matrix.min()),abs(matrix.max())),vmax=max(abs(matrix.min()),abs(matrix.max())))
plt.xticks(range(len(inflations)),[f"{i:.0%}" for i in inflations]);plt.yticks(range(len(shocks)),[f"{s:+.0%}" for s in shocks])
plt.xlabel("Expense growth");plt.ylabel("Contribution shock")
for a in range(len(shocks)):
    for b in range(len(inflations)):
        plt.text(b,a,f"{matrix[a,b]:.0f}",ha="center",va="center",fontsize=9)
plt.colorbar(label="Ending net assets proxy ($ thousands)")
plt.title("One-year reverse stress sensitivity")
plt.tight_layout();plt.savefig(OUT/"sensitivity_heatmap.png",dpi=180);plt.close()
plt.figure(figsize=(7,4))
plt.plot([x["rate_shock_bp"] for x in market],[x["estimated_pnl_usd"]/1000 for x in market],marker="o")
plt.axhline(0,color="gray",linewidth=1);plt.xlabel("Parallel yield shock (basis points)");plt.ylabel("Estimated P&L ($ thousands)")
plt.title("Hypothetical fixed-income portfolio | Rate sensitivity")
plt.tight_layout();plt.savefig(OUT/"market_risk.png",dpi=180);plt.close()
print("PASS: historical reconciliation, scenario roll-forward, and DV01 checks.")
