"""CreditLens Africa - Project 1: Loan-book health check (demonstration).

Data: "Default of Credit Card Clients" (Yeh & Lien, 2009; UCI Machine Learning
Repository), 30,000 credit card accounts of a Taiwanese bank, April-September 2005,
with the default outcome for October 2005. Amounts are in New Taiwan dollars (NT$).
Licence: CC BY 4.0. DOI 10.24432/C55S3H. See data/README.md for how to get the file.

Repayment status codes (PAY_*): -2 no balance, -1 paid in full, 0 revolving and up to
date, 1..8 = months behind (9 = 9+). PAY_0 is September, PAY_2 August ... PAY_6 April.
BILL_AMT1..6 = statement balance Sep..Apr. Negative balances (credits) count as zero.

Coding note: a 1-month status appears only in September (3,688 accounts); April-August
carry almost none (PAY_2 has 28, PAY_6 none). So month-to-month trends and roll rates use
"2+ months behind" (PAR60) and "3+ months" (PAR90), which are coded the same way in
every month. The September snapshot reports all buckets.

Run: python analysis.py data/UCI_Credit_Card.csv outputs
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

BLUE, LBLUE, PINK, RED, GRAY, INK = "#0d3a9e", "#3f6fd8", "#f2a7b1", "#e01e37", "#9aa3b5", "#0b1633"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": "#c9d1e3",
    "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK, "axes.titleweight": "bold",
    "axes.titlesize": 13, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#e6eaf3", "grid.linewidth": 0.8, "axes.axisbelow": True,
})

d = pd.read_csv(SRC, encoding="utf-8-sig")
d = d.rename(columns={"default payment next month": "DEFAULT_OCT", "PAY_0": "PAY_1"})
MONTHS = ["Apr", "May", "Jun", "Jul", "Aug", "Sep"]          # index 6..1
PAY = {m: f"PAY_{i}" for m, i in zip(MONTHS, [6, 5, 4, 3, 2, 1])}
BAL = {m: f"BILL_AMT{i}" for m, i in zip(MONTHS, [6, 5, 4, 3, 2, 1])}
for m in MONTHS:
    d[BAL[m]] = d[BAL[m]].clip(lower=0)

R = {"n_accounts": int(len(d))}

# ---------- 1. September snapshot by arrears bucket ----------
def bucket(s):
    return pd.cut(s, [-10, 0, 1, 2, 99], labels=["Current", "1 month", "2 months", "3+ months"])

d["BKT_SEP"] = bucket(d[PAY["Sep"]])
snap = d.groupby("BKT_SEP", observed=False).agg(
    accounts=("ID", "size"), balance=(BAL["Sep"], "sum"), defaults_oct=("DEFAULT_OCT", "sum"))
snap["acct_share"] = snap.accounts / snap.accounts.sum()
snap["bal_share"] = snap.balance / snap.balance.sum()
snap["default_rate_oct"] = snap.defaults_oct / snap.accounts
snap["bal_expected_to_default"] = snap.balance * snap.default_rate_oct
snap.to_csv(OUT / "t1_september_snapshot.csv")
tot_bal = d[BAL["Sep"]].sum()
R["sep_total_balance"] = float(tot_bal)
R["sep_par30_bal"] = float(snap.loc[["1 month", "2 months", "3+ months"], "balance"].sum() / tot_bal)
R["sep_par60_bal"] = float(snap.loc[["2 months", "3+ months"], "balance"].sum() / tot_bal)
R["sep_par90_bal"] = float(snap.loc["3+ months", "balance"] / tot_bal)
R["sep_par30_accts"] = float((d[PAY["Sep"]] >= 1).mean())
R["oct_default_rate"] = float(d.DEFAULT_OCT.mean())
R["default_rate_by_bucket"] = snap.default_rate_oct.round(4).to_dict()
R["share_of_oct_defaults_from_current"] = float(snap.loc["Current", "defaults_oct"] / d.DEFAULT_OCT.sum())

# ---------- 2. Monthly PAR trend (consistent definitions) ----------
trend = []
for m in MONTHS:
    b = d[BAL[m]]
    p = d[PAY[m]]
    trend.append({"month": m, "balance": b.sum(),
                  "par60_bal": b[p >= 2].sum() / b.sum(), "par90_bal": b[p >= 3].sum() / b.sum(),
                  "par60_accts": (p >= 2).mean(), "par90_accts": (p >= 3).mean()})
trend = pd.DataFrame(trend).set_index("month")
trend.to_csv(OUT / "t2_monthly_par_trend.csv")
R["trend"] = trend.round(4).to_dict(orient="index")

# ---------- 3. Roll rates Apr->Aug (4 transitions, same coding) ----------
def b3(s):
    return pd.cut(s, [-10, 0, 2, 99], labels=["Current", "2 months", "3+ months"])

pairs = []
for a, b in zip(MONTHS[:4], MONTHS[1:5]):
    pairs.append(pd.DataFrame({"from": b3(d[PAY[a]]), "to": b3(d[PAY[b]])}))
pp = pd.concat(pairs, ignore_index=True)
roll = pd.crosstab(pp["from"], pp["to"], normalize="index")
roll_n = pd.crosstab(pp["from"], pp["to"])
roll.to_csv(OUT / "t3_roll_rates_apr_aug.csv")
roll_n.to_csv(OUT / "t3_roll_counts_apr_aug.csv")
R["roll_rates"] = roll.round(4).to_dict(orient="index")

# ---------- 4. Segments (September) ----------
d["LIMIT_BAND"] = pd.cut(d.LIMIT_BAL, [0, 50_000, 100_000, 200_000, 300_000, 10**7],
                         labels=["Up to 50k", "50k-100k", "100k-200k", "200k-300k", "Over 300k"])
d["AGE_BAND"] = pd.cut(d.AGE, [0, 25, 35, 45, 55, 120], labels=["Up to 25", "26-35", "36-45", "46-55", "56+"])
d["EDU"] = d.EDUCATION.map({1: "Graduate school", 2: "University", 3: "High school"}).fillna("Other or unknown")
d["UTIL"] = np.where(d.LIMIT_BAL > 0, d[BAL["Sep"]] / d.LIMIT_BAL, np.nan)
d["UTIL_BAND"] = pd.cut(d.UTIL, [-0.01, 0.3, 0.6, 0.9, 99], labels=["Under 30%", "30-60%", "60-90%", "90%+"])

def seg(col):
    g = d.groupby(col, observed=False)
    out = pd.DataFrame({
        "accounts": g.size(), "balance": g[BAL["Sep"]].sum(),
        "par30_bal": g.apply(lambda x: x.loc[x[PAY["Sep"]] >= 1, BAL["Sep"]].sum() / max(x[BAL["Sep"]].sum(), 1)),
        "default_rate_oct": g.DEFAULT_OCT.mean()})
    out["bal_share"] = out.balance / out.balance.sum()
    return out

segs = {c: seg(c) for c in ["LIMIT_BAND", "AGE_BAND", "EDU", "UTIL_BAND"]}
for c, t in segs.items():
    t.to_csv(OUT / f"t4_segment_{c.lower()}.csv")
R["segments"] = {c: t.round(4).to_dict(orient="index") for c, t in segs.items()}

# ---------- 5. Concentration ----------
bal = d[BAL["Sep"]].sort_values(ascending=False).to_numpy()
cum = bal.cumsum() / bal.sum()
n = len(bal)
R["conc_top1pct"] = float(cum[int(n * 0.01) - 1])
R["conc_top10pct"] = float(cum[int(n * 0.10) - 1])
R["conc_top20pct"] = float(cum[int(n * 0.20) - 1])
R["zero_balance_accts"] = int((bal == 0).sum())
top10 = d.nlargest(int(n * 0.10), BAL["Sep"])
R["top10pct_par30_bal"] = float(top10.loc[top10[PAY["Sep"]] >= 1, BAL["Sep"]].sum() / top10[BAL["Sep"]].sum())
R["top10pct_default_rate"] = float(top10.DEFAULT_OCT.mean())

# ---------- 6. Early-warning: current accounts with a history ----------
cur = d[d[PAY["Sep"]] <= 0].copy()
hist = cur[[PAY[m] for m in MONTHS[:5]]].max(axis=1)
cur["EW"] = np.select([hist >= 2, cur.UTIL >= 0.9], ["Behind 2+ months in Apr-Aug", "Never behind, using 90%+ of limit"],
                      "Never behind, under 90% of limit")
ew = cur.groupby("EW").agg(accounts=("ID", "size"), balance=(BAL["Sep"], "sum"),
                           defaults_oct=("DEFAULT_OCT", "sum"), default_rate_oct=("DEFAULT_OCT", "mean"))
ew.to_csv(OUT / "t5_early_warning_current_accounts.csv")
R["early_warning"] = ew.round(4).to_dict(orient="index")

# Months behind (2+) in the last six months vs October default, all accounts
d["MONTHS_2PLUS"] = (d[[PAY[m] for m in MONTHS]] >= 2).sum(axis=1)
mb = d.groupby("MONTHS_2PLUS").agg(accounts=("ID", "size"), default_rate_oct=("DEFAULT_OCT", "mean"))
mb.to_csv(OUT / "t6_months_behind_vs_default.csv")
R["months_behind"] = mb.round(4).to_dict(orient="index")

(OUT / "results.json").write_text(json.dumps(R, indent=2, default=float))

# ================= Charts =================
def pct(ax, axis="y"):
    f = matplotlib.ticker.PercentFormatter(1.0, decimals=0)
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(f)

def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=180)
    plt.close(fig)

# C1 snapshot: share of balance and next-month default rate by bucket
fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
cols = [LBLUE, PINK, "#f06b7d", RED]
labels = list(snap.index)
axs[0].bar(labels, snap.bal_share, color=cols, width=0.6)
for i, v in enumerate(snap.bal_share):
    axs[0].text(i, v + 0.01, f"{v:.0%}", ha="center", color=INK)
axs[0].set_title("Share of September balance by arrears")
pct(axs[0])
axs[1].bar(labels, snap.default_rate_oct, color=cols, width=0.6)
for i, v in enumerate(snap.default_rate_oct):
    axs[1].text(i, v + 0.01, f"{v:.0%}", ha="center", color=INK)
axs[1].set_title("Share of accounts defaulting in October")
pct(axs[1])
axs[1].set_ylim(0, 1)
save(fig, "c1_september_snapshot.png")

# C2 trend
fig, ax = plt.subplots(figsize=(9, 4.2))
x = range(len(MONTHS))
ax.plot(x, trend.par60_bal, color=BLUE, lw=2.2, marker="o", ms=7, label="2+ months behind (PAR60)")
ax.plot(x, trend.par90_bal, color=RED, lw=2.2, marker="o", ms=7, label="3+ months behind (PAR90)")
for s, c in [("par60_bal", BLUE), ("par90_bal", RED)]:
    ax.annotate(f"{trend[s].iloc[-1]:.1%}", (5, trend[s].iloc[-1]), xytext=(8, 0), textcoords="offset points",
                va="center", color=INK)
    ax.annotate(f"{trend[s].iloc[0]:.1%}", (0, trend[s].iloc[0]), xytext=(-8, 0), textcoords="offset points",
                va="center", ha="right", color=INK)
ax.set_xticks(list(x), [m + " 2005" for m in MONTHS])
ax.set_xlim(-0.6, 5.6)
ax.set_ylim(0, max(trend.par60_bal) * 1.25)
pct(ax)
ax.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(0.04))
ax.axvspan(4.5, 5.6, color="#eef1f8", zorder=0)
ax.text(5.05, max(trend.par60_bal) * 1.18, "Status coding\nchanges in Sep", ha="center", va="top", fontsize=9, color="#4a5677")
ax.set_title("Portfolio at risk, share of balance, April to September 2005")
ax.legend(frameon=False, loc="upper left")
save(fig, "c2_monthly_par_trend.png")

# C3 roll-rate heatmap
fig, ax = plt.subplots(figsize=(6.6, 4.4))
im = ax.imshow(roll.to_numpy(), cmap="Blues", vmin=0, vmax=1)
ax.set_xticks(range(3), roll.columns)
ax.set_yticks(range(3), roll.index)
ax.set_xlabel("Status next month")
ax.set_ylabel("Status this month")
ax.grid(False)
for i in range(3):
    for j in range(3):
        v = roll.iat[i, j]
        ax.text(j, i, f"{v:.0%}", ha="center", va="center", color="white" if v > 0.5 else INK, fontsize=12)
ax.set_title("Monthly roll rates, April to August 2005")
save(fig, "c3_roll_rates.png")

# C4 segments: PAR30 by limit band and utilisation band
fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
for ax, c, t in [(axs[0], "LIMIT_BAND", "credit limit (NT$)"), (axs[1], "UTIL_BAND", "share of limit used")]:
    s = segs[c]
    ax.bar([str(i) for i in s.index], s.default_rate_oct, color=BLUE, width=0.6)
    for i, v in enumerate(s.default_rate_oct):
        ax.text(i, v + 0.008, f"{v:.0%}", ha="center", color=INK)
    ax.set_title(f"October default rate by {t}")
    pct(ax)
    ax.set_ylim(0, max(s.default_rate_oct) * 1.25)
    ax.tick_params(axis="x", labelsize=9.5)
save(fig, "c4_segments.png")

# C5 early warning among current accounts
fig, ax = plt.subplots(figsize=(9, 3.6))
order = ["Never behind, under 90% of limit", "Never behind, using 90%+ of limit", "Behind 2+ months in Apr-Aug"]
e = ew.reindex(order)
ax.barh(order, e.default_rate_oct, color=[LBLUE, PINK, RED], height=0.55)
for i, (v, nacc) in enumerate(zip(e.default_rate_oct, e.accounts)):
    ax.text(v + 0.008, i, f"{v:.0%}  ({nacc:,} accounts)", va="center", color=INK)
pct(ax, "x")
ax.set_xlim(0, max(e.default_rate_oct) * 1.6)
ax.invert_yaxis()
ax.set_title("Accounts up to date in September: October default rate")
save(fig, "c5_early_warning.png")

# C6 concentration (Lorenz-style)
fig, ax = plt.subplots(figsize=(6.6, 4.4))
xs = np.arange(1, n + 1) / n
ax.plot(xs, cum, color=BLUE, lw=2.2)
ax.plot([0, 1], [0, 1], color=GRAY, lw=1, ls="--")
ax.scatter([0.10], [R["conc_top10pct"]], color=RED, s=60, zorder=3)
ax.annotate(f"Largest 10% of accounts hold {R['conc_top10pct']:.0%} of balance", (0.10, R["conc_top10pct"]),
            xytext=(14, -18), textcoords="offset points", color=INK)
pct(ax)
pct(ax, "x")
ax.set_xlabel("Accounts, largest balance first")
ax.set_ylabel("Cumulative share of balance")
ax.set_title("Balance concentration, September 2005")
save(fig, "c6_concentration.png")

print(json.dumps({k: v for k, v in R.items() if not isinstance(v, dict)}, indent=1))
