# Loan-book health check

A worked example of a lender's loan-book health check, run in Python on 30,000 real credit accounts. It is the demonstration project for [CreditLens Africa](https://creditlens.co.ke), a credit risk partner for Kenyan Saccos and microfinance lenders.

**Key finding:** 48% of next month's defaults came from accounts that were still current, so watching arrears alone misses about half the problem. A simple two-flag early-warning rule separates current accounts that default at 27% from those that default at 11%.

## What it measures

1. **Where the book stands:** balance and accounts by arrears bucket, and each bucket's default rate the following month.
2. **Which way it is moving:** portfolio at risk (PAR60, PAR90) month by month, April to September.
3. **How accounts move:** month-to-month roll rates between current, 2 months behind and 3+ months behind.
4. **Where the risk sits:** default and arrears by credit limit, use of limit, age and education.
5. **Early-warning list:** current accounts flagged by past arrears and high use of limit.
6. **Concentration:** how much of the balance sits in the largest accounts.

## Headline results

| Measure | Result |
|---|---|
| Balance 1+ month behind (September) | 19.4% of NT$1.54 billion |
| Balance 2+ months behind, April to August | rose from 13.1% to 15.2% |
| Accounts that defaulted in October | 22.1% |
| October defaults that were current in September | 48% |
| Default rate, current accounts with past 2+ month arrears | 27% |
| Default rate, current accounts never behind, under 90% of limit | 11% |
| Default rate, limits up to NT$50,000 vs over NT$300,000 | 32% vs 13% |
| Balance held by the largest 10% of accounts | 45% |

The full write-up is in [report/loan-book-health-check-report.pdf](report/loan-book-health-check-report.pdf).

![Arrears snapshot](outputs/c1_september_snapshot.png)
![Portfolio at risk trend](outputs/c2_monthly_par_trend.png)
![Roll rates](outputs/c3_roll_rates.png)
![Risk by segment](outputs/c4_segments.png)
![Early warning](outputs/c5_early_warning.png)
![Concentration](outputs/c6_concentration.png)

## Run it yourself

1. Get the data file as described in [data/README.md](data/README.md).
2. Install the packages: `pip install -r requirements.txt`
3. Run: `python analysis.py data/UCI_Credit_Card.csv outputs`

The charts (PNG), tables (CSV) and `results.json` are written to `outputs/`.

## Notes on method

- The dataset records a one-month-behind status in September but almost never in April to August. Trends and roll rates therefore use 2+ months behind (PAR60) and 3+ months (PAR90), which are recorded the same way every month.
- Negative balances (credits) count as zero.
- The dataset's gender field is left out on purpose. A lender should not set credit policy on it.
- This is a credit card book from Taiwan in 2005, not a Sacco or microfinance book. The levels are not benchmarks for Kenyan lenders; the method is what carries over.

## Data source and licence

Yeh, I. (2009). Default of Credit Card Clients [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C55S3H

The dataset is published under the [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/) licence. The data file is not included in this repository; see [data/README.md](data/README.md).

## Author

George Kimani, CPA-K. Founder, CreditLens Africa. Master of Decision Analytics (Financial Analytics) student, Virginia Commonwealth University.
