
# app.py — Page 1: Date Range & Upload
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Vendor Payment Summary", page_icon="\U0001F4BC", layout="wide")

st.title("\U0001F4BC Vendor Payment Summary — Date Range & Upload")
st.caption("Page 1 of 2: Upload data and choose the date range. Then open the 'Vendor Payment Summary' page.")

# Initialize session state keys
for key in ["raw_df", "filtered_df", "date_col", "vendor_col", "invoice_col", "paid_col", "bank_col", "start_date", "end_date"]:
    if key not in st.session_state:
        st.session_state[key] = None

with st.sidebar:
    st.markdown("### \U0001F4C4 Upload File")
    uploaded_file = st.file_uploader("Upload vendor payments file (CSV or Excel)", type=["csv", "xlsx", "xls"], help="Columns needed: Date, Vendor, InvoiceAmount, PaidAmount, BankAccount")

    st.markdown("---")
    st.markdown("### \U0001F5D3️ Date Range")
    start_date = st.date_input("Start date", value=None)
    end_date = st.date_input("End date", value=None)

    if start_date and end_date and start_date > end_date:
        st.error("Start date must be on or before End date.")

    # Save to session_state
    st.session_state["start_date"] = start_date
    st.session_state["end_date"] = end_date

# Helpers

def try_parse_dates(series):
    try:
        return pd.to_datetime(series, errors='coerce')
    except Exception:
        return pd.to_datetime(series.astype(str), errors='coerce')

# Bank normalization

def normalize_bank(x: str) -> str:
    if pd.isna(x):
        return "Others"
    s = str(x).strip().upper()
    s = s.replace("-", " ").replace("_", " ")
    if "HDFC" in s or "CURRENT" in s:
        if "OD" in s:
            return "HDFC OD"
        return "HDFC CA"
    if "KOTAK" in s or "KOTAKA" in s or "KOTK" in s:
        return "Kotak"
    return "Others"

# Load the file
if uploaded_file is not None:
    try:
        if uploaded_file.name.lower().endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        elif uploaded_file.name.lower().endswith(".xlsx"):
            df = pd.read_excel(uploaded_file, engine="openpyxl")
        else:
            df = pd.read_excel(uploaded_file, engine="xlrd")
    except Exception as e:
        st.error(f"Failed to read file: {e}")
        df = None

    if df is not None and not df.empty:
        st.session_state["raw_df"] = df.copy()
        st.success(f"Loaded {len(df)} rows.")

        st.markdown("### \U0001F527 Map Your Columns")
        cols = list(df.columns)
        c1, c2, c3 = st.columns(3)
        with c1:
            date_col = st.selectbox("Date column", options=cols, index=0 if len(cols)>0 else None)
            vendor_col = st.selectbox("Vendor column", options=cols, index=min(1, len(cols)-1))
        with c2:
            invoice_col = st.selectbox("Invoice amount column", options=cols, index=min(2, len(cols)-1))
            paid_col = st.selectbox("Paid amount column", options=cols, index=min(3, len(cols)-1))
        with c3:
            bank_col = st.selectbox("Bank column", options=cols, index=min(4, len(cols)-1))

        st.session_state["date_col"] = date_col
        st.session_state["vendor_col"] = vendor_col
        st.session_state["invoice_col"] = invoice_col
        st.session_state["paid_col"] = paid_col
        st.session_state["bank_col"] = bank_col

        # Prepare dataframe
        work_df = df[[date_col, vendor_col, invoice_col, paid_col, bank_col]].copy()
        work_df.rename(columns={date_col: "Date", vendor_col: "Vendor", invoice_col: "InvoiceAmount", paid_col: "PaidAmount", bank_col: "BankAccount"}, inplace=True)

        work_df["Date"] = try_parse_dates(work_df["Date"]).dt.date
        # Numeric coerce
        for num_col in ["InvoiceAmount", "PaidAmount"]:
            work_df[num_col] = pd.to_numeric(work_df[num_col], errors='coerce').fillna(0.0)

        work_df["BankBucket"] = work_df["BankAccount"].apply(normalize_bank)
        work_df["Outstanding"] = (work_df["InvoiceAmount"] - work_df["PaidAmount"]).clip(lower=0)

        # Apply date filter
        if st.session_state["start_date"] and st.session_state["end_date"]:
            sd = st.session_state["start_date"]
            ed = st.session_state["end_date"]
            mask = (work_df["Date"] >= sd) & (work_df["Date"] <= ed)
            filtered_df = work_df.loc[mask].copy()
        else:
            filtered_df = work_df.copy()

        st.session_state["filtered_df"] = filtered_df

        st.markdown("### ✅ Preview (Filtered)")
        st.dataframe(filtered_df.head(50), use_container_width=True)

        st.info("Open the **Vendor Payment Summary** page from the left sidebar to view totals and breakdowns.")
    else:
        st.warning("No data found in the uploaded file.")
else:
    st.info("Upload a CSV/Excel file from the sidebar to begin.")
