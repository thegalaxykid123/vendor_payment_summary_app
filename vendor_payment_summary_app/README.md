# Vendor Payment Summary App (Streamlit)

A simple 2-page Streamlit app:

1. **Date Range & Upload** – Select start date and end date, upload your vendor payments file (CSV or Excel), and configure column mappings.
2. **Vendor Payment Summary** – View totals and breakdowns:
   - **Total Amount** (sum of invoice amounts)
   - **Total Amount to be Paid** (outstanding = invoice - paid)
   - **Total Amount Paid**
   - Bank-wise split: **HDFC CA | HDFC OD | Kotak | Others**
   - Vendor-wise summary table and quick filters.

## Expected Data Columns
Your file must include at least the following columns (you can map them in the UI if your names differ):
- **Date** (the transaction/invoice date)
- **Vendor** (party name)
- **InvoiceAmount** (total bill amount)
- **PaidAmount** (amount actually paid)
- **BankAccount** (one of HDFC CA, HDFC OD, Kotak, Others — synonyms are handled)

Optional: **Reference** (invoice no., UTR, notes)

## Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Cloud
- Push this folder to GitHub.
- Open https://share.streamlit.io, select your repo, and set `app.py` as the entry point.

## Notes
- Data is filtered by the chosen date range.
- Bank names are normalized to the four buckets above.
- Outstanding is clamped at ≥ 0 to avoid negative values due to overpayment.
