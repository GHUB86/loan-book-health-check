# Data

This analysis uses the "Default of Credit Card Clients" dataset (Yeh, 2009), published by the UCI Machine Learning Repository under the CC BY 4.0 licence.

- Dataset page: https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients
- DOI: https://doi.org/10.24432/C55S3H

The file is not stored in this repository. To run the analysis:

1. Download the dataset from the page above. It comes as an Excel file, "default of credit card clients.xls".
2. Open it and delete the first row (X1, X2, ...), so the column names (ID, LIMIT_BAL, ... "default payment next month") are the top row.
3. Save it as CSV in this folder, named `UCI_Credit_Card.csv`.

The analysis expects these columns: ID, LIMIT_BAL, SEX, EDUCATION, MARRIAGE, AGE, PAY_0, PAY_2 to PAY_6, BILL_AMT1 to BILL_AMT6, PAY_AMT1 to PAY_AMT6, and "default payment next month".
