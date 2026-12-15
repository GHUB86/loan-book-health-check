![CreditLens Africa: Credit Risk Analytics](assets/upload-397a0bd7b5b336fb.png)

# Loan-book health check

A worked example of a lender's loan-book health check, run in Python on 30,000 real credit accounts. It is the demonstration project for [CreditLens Africa](https://creditlens.co.ke), a credit risk partner for Kenyan Saccos and microfinance lenders.

**Key finding:** 48% of next month's defaults came from accounts that were still current, so watching arrears alone misses about half the problem. A simple two-flag early-warning rule separates current accounts that default at 27% from those that default at 11%.

> **About the data:** this is the public UCI "Default of Credit Card Clients" dataset, a credit card book from Taiwan in 2005. Amounts are in New Taiwan dollars (NT$). It is not a Kenyan Sacco or microfinance book, so the levels are not benchmarks; the method is what carries over.

## The six checks at a glance

| | |
|---|---|
| ![Arrears snapshot](outputs/upload-cdd850f09a253f6e.png)<br>**1. Where the book stands.** 19.4% of the September balance was 1+ month behind.<br>*A Sacco would:* run this snapshot at every month-end and hold it against a PAR limit the board has agreed. | ![Portfolio at risk trend](outputs/upload-0c40feabfaab3358.png)<br>**2. Which way it is moving.** Balance 2+ months behind rose from 13.1% to 15.2% between April and August.<br>*A Sacco would:* track PAR60 and PAR90 every month and review new lending when they rise for several months running. |
| ![Roll rates](outputs/upload-427ee48694b70f9c.png)<br>**3. How accounts move.** Month-to-month roll rates between current, 2 months behind and 3+ months behind.<br>*A Sacco would:* use roll rates to set collection effort and provisions by bucket, not by gut feel. | ![Risk by segment](outputs/upload-9fa3ef11f99be144.png)<br>**4. Where the risk sits.** Limits up to NT$50,000 defaulted at 32%, against 13% for limits over NT$300,000.<br>*A Sacco would:* check small, new loans more closely and price them for their higher risk. |
| ![Early warning](outputs/upload-a53beef9f4cc05b9.png)<br>**5. Early-warning list.** Current accounts with past 2+ month arrears defaulted at 27%, against 11% for those never behind and under 90% of their limit.<br>*A Sacco would:* call flagged members before their next due date, while they are still current. | ![Concentration](outputs/upload-db2bf83f0e7c310f.png)<br>**6. Concentration.** The largest 10% of accounts held 45% of the balance.<br>*A Sacco would:* review its largest borrowers one by one and set a single-borrower limit. |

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
