"""Interactive Streamlit Web Application for CoE Exam Claim Management."""

import streamlit as st
from app.engine import ClaimProcessor
from app.models import DUTY_DEFINITIONS
from app.validator import run_audit_checks

st.set_page_config(page_title="CoE Exam Claim Management System", page_icon="🎓", layout="wide")
st.title("🎓 Controller of Examinations — End Semester Claim Management")
st.caption("Er. Perumal Manimekalai College of Engineering, Hosur")

with st.sidebar:
    st.header("Workbook Source")
    uploaded_file = st.file_uploader("Upload Claim Workbook (.xlsx)", type=["xlsx"])
    source_path = uploaded_file if uploaded_file is not None else "data/sample_claims.xlsx"

if "processor" not in st.session_state or uploaded_file is not None:
    st.session_state.processor = ClaimProcessor(source_path)

processor: ClaimProcessor = st.session_state.processor

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Consolidated Abstracts",
    "🏦 NEFT Payout Statements",
    "➕ Log New Duty Entry",
    "🛡️ Audit & Bank Validation",
    "📑 Duty-Wise Sheets",
])

with tab1:
    col1, col2, col3 = st.columns(3)
    int_abs = processor.get_consolidated_abstract("Internal")
    ext_abs = processor.get_consolidated_abstract("External")
    int_total = int_abs["Form_Entry_Total"].sum()
    ext_total = ext_abs["Form_Entry_Total"].sum()
    col1.metric("Internal Faculty Payout", f"₹ {int_total:,.2f}", f"{int(int_abs['Total_Units'].sum())} Units")
    col2.metric("External Examiner Payout", f"₹ {ext_total:,.2f}", f"{int(ext_abs['Total_Units'].sum())} Units")
    col3.metric("Grand Total Remuneration", f"₹ {int_total + ext_total:,.2f}")
    st.subheader("Internal Faculty — Category-Wise Abstract (Part A)")
    st.dataframe(int_abs, use_container_width=True, hide_index=True)
    st.subheader("External Examiners — Category-Wise Abstract (Part A)")
    st.dataframe(ext_abs, use_container_width=True, hide_index=True)

with tab2:
    cat_choice = st.radio("Select Statement Category", ["Internal", "External"], horizontal=True)
    payout_df = processor.get_consolidated_payout(cat_choice)
    st.dataframe(payout_df, use_container_width=True, hide_index=True)
    st.download_button(
        label=f"⬇️ Download {cat_choice} NEFT Statement (CSV)",
        data=payout_df.to_csv(index=False).encode("utf-8"),
        file_name=f"NEFT_Payout_{cat_choice}.csv",
        mime="text/csv",
    )

with tab3:
    st.subheader("Add Daily Examination Duty Entry")
    with st.form("new_duty_form"):
        c1, c2, c3 = st.columns(3)
        date_val = c1.text_input("Date (DD.MM.YYYY)", value="27.11.2026")
        session_val = c2.selectbox("Session", ["FN", "AN", "FN & AN", "Full Day"])
        duty_val = c3.selectbox("Duty Type", [d[0] for d in DUTY_DEFINITIONS])
        c4, c5, c6 = st.columns(3)
        faculty_list = sorted(processor.directory_df["Name_Raw"].unique().tolist())
        faculty_val = c4.selectbox("Faculty / Examiner Name", faculty_list)
        board_val = c5.text_input("Hall No / Subject / Board", value="HALL NO CSE SH1")
        units_val = c6.number_input("Units Count", min_value=0.0, value=1.0, step=1.0)
        tada_val = st.number_input("TA / DA (INR)", min_value=0.0, value=0.0, step=50.0)
        if st.form_submit_button("Add Duty Entry"):
            processor.add_duty_entry(date_val, session_val, duty_val, faculty_val, board_val, units_val, tada_val)
            st.success(f"Added {duty_val} entry for {faculty_val}!")

with tab4:
    st.subheader("Automated Compliance & Bank Account Audit")
    audits = run_audit_checks(processor)
    for title, df_issue in audits.items():
        label = title.replace("_", " ").title()
        with st.expander(f"{label} ({len(df_issue)})", expanded=len(df_issue) > 0):
            if df_issue.empty:
                st.success("No anomalies detected.")
            else:
                st.warning(f"Found {len(df_issue)} record(s) requiring attention.")
                st.dataframe(df_issue, use_container_width=True, hide_index=True)

with tab5:
    selected_duty = st.selectbox("Select Duty Sheet", [d[0] for d in DUTY_DEFINITIONS])
    st.dataframe(processor.get_duty_sheet(selected_duty), use_container_width=True, hide_index=True)
