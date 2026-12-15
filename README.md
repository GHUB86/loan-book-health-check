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

The full write-up is in [the report (PDF)](report/upload-eb30f4b4bfbc1ae3.pdf).

![Arrears snapshot](outputs/upload-cdd850f09a253f6e.png)
![Portfolio at risk trend](outputs/upload-0c40feabfaab3358.png)
![Roll rates](outputs/upload-427ee48694b70f9c.png)
![Risk by segment](outputs/upload-9fa3ef11f99be144.png)
![Early warning](outputs/upload-a53beef9f4cc05b9.png)
![Concentration](outputs/upload-db2bf83f0e7c310f.png)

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
