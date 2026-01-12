
# pages/02_Vendor_Payment_Summary.py — Page 2: Summary
import streamlit as st
import pandas as pd
import io

st.title("\U0001F4CA Vendor Payment Summary")
st.caption("Page 2 of 2: KPIs, bank-wise split (HDFC CA, HDFC OD, Kotak, Others), vendor-wise summary, and exports.")

if "filtered_df" not in st.session_state or st.session_state["filtered_df"] is None:
    st.warning("Please upload data on Page 1 and optionally select a date range.")
    st.stop()

filtered_df = st.session_state["filtered_df"].copy()
if filtered_df.empty:
    st.warning("No rows in the current filter. Adjust date range or upload a different file.")
    st.stop()

# KPI metrics
total_amount = float(filtered_df["InvoiceAmount"].sum())
total_paid = float(filtered_df["PaidAmount"].sum())
total_outstanding = float(filtered_df["Outstanding"].sum())

c1, c2, c3 = st.columns(3)
with c1:
    st.metric("Total Amount", f"₹{total_amount:,.2f}")
with c2:
    st.metric("Total Amount to be Paid", f"₹{total_outstanding:,.2f}")
with c3:
    st.metric("Total Amount Paid", f"₹{total_paid:,.2f}")

st.markdown("---")

# Bank-wise breakdown
bank_order = ["HDFC CA", "HDFC OD", "Kotak", "Others"]
bank_summary = (
    filtered_df.groupby("BankBucket", dropna=False)
    .agg(InvoiceAmount=("InvoiceAmount", "sum"),
         PaidAmount=("PaidAmount", "sum"),
         Outstanding=("Outstanding", "sum"))
    .reindex(bank_order)
    .fillna(0.0)
)

st.subheader("\U0001F3E6 Bank-wise Breakdown")
st.dataframe(
    bank_summary.style.format({
        "InvoiceAmount": "₹{:.2f}",
        "PaidAmount": "₹{:.2f}",
        "Outstanding": "₹{:.2f}"
    }),
    use_container_width=True
)

st.bar_chart(bank_summary[["InvoiceAmount", "PaidAmount", "Outstanding"]])

st.markdown("---")

# Vendor-wise summary
vendor_summary = (
    filtered_df.groupby("Vendor", dropna=False)
    .agg(InvoiceAmount=("InvoiceAmount", "sum"),
         PaidAmount=("PaidAmount", "sum"),
         Outstanding=("Outstanding", "sum"))
    .sort_values(by="Outstanding", ascending=False)
)

st.subheader("\U0001F464 Vendor-wise Summary")
st.dataframe(
    vendor_summary.style.format({
        "InvoiceAmount": "₹{:.2f}",
        "PaidAmount": "₹{:.2f}",
        "Outstanding": "₹{:.2f}"
    }),
    use_container_width=True
)

# Quick filters & refined vendor view
st.markdown("### \U0001F50E Quick Filters")
bank_filter = st.multiselect(
    "Bank bucket",
    options=bank_order,
    default=bank_order
)

ven_df = filtered_df[filtered_df["BankBucket"].isin(bank_filter)].copy()
ven_summary_filtered = (
    ven_df.groupby("Vendor", dropna=False)
    .agg(InvoiceAmount=("InvoiceAmount", "sum"),
         PaidAmount=("PaidAmount", "sum"),
         Outstanding=("Outstanding", "sum"))
    .sort_values(by="Outstanding", ascending=False)
)
st.dataframe(
    ven_summary_filtered.style.format({
        "InvoiceAmount": "₹{:.2f}",
        "PaidAmount": "₹{:.2f}",
        "Outstanding": "₹{:.2f}"
    }),
    use_container_width=True
)

st.markdown("---")

# At a Glance
st.markdown("### \U0001F9FE At a Glance")
at_a_glance = pd.DataFrame([{
    "Total Amount": total_amount,
    "Total Amount to be Paid": total_outstanding,
    "Total Amount Paid": total_paid,
    "HDFC CA Outstanding": bank_summary.loc["HDFC CA", "Outstanding"] if "HDFC CA" in bank_summary.index else 0.0,
    "HDFC OD Outstanding": bank_summary.loc["HDFC OD", "Outstanding"] if "HDFC OD" in bank_summary.index else 0.0,
    "Kotak Outstanding": bank_summary.loc["Kotak", "Outstanding"] if "Kotak" in bank_summary.index else 0.0,
    "Others Outstanding": bank_summary.loc["Others", "Outstanding"] if "Others" in bank_summary.index else 0.0,
}])

st.dataframe(at_a_glance.style.format("₹{:.2f}"), use_container_width=True)

# Export section
st.markdown("### ⬇️ Export")

@st.cache_data
def to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=True).encode("utf-8")

@st.cache_data
def build_excel_package() -> bytes:
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        kpi = pd.DataFrame({
            "Metric": ["Total Amount", "Total Amount to be Paid", "Total Amount Paid"],
            "Value": [total_amount, total_outstanding, total_paid]
        })
        kpi.to_excel(writer, index=False, sheet_name="KPIs")
        bank_summary.to_excel(writer, sheet_name="Bank Summary")
        vendor_summary.to_excel(writer, sheet_name="Vendor Summary")
        filtered_df.to_excel(writer, index=False, sheet_name="Filtered Data")
    return output.getvalue()

col_a, col_b, col_c = st.columns(3)
with col_a:
    st.download_button("Download Bank-wise CSV", data=to_csv_bytes(bank_summary), file_name="bank_summary.csv", mime="text/csv")
with col_b:
    st.download_button("Download Vendor-wise CSV", data=to_csv_bytes(vendor_summary), file_name="vendor_summary.csv", mime="text/csv")
with col_c:
    st.download_button("Download Excel (All Sheets)", data=build_excel_package(), file_name="vendor_payment_summary.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
