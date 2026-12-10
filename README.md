# End Semester Examination Claim & Remuneration Management System

A Python-based automation, validation, and interactive web application designed to replace and extend the **Office of the Controller of Examinations — End Semester Examination Claim Management** Excel workbook.

## Features

- **Automated Remuneration Engine (`app/engine.py`)**:
  - Parses `Master_Rates`, `Master_Faculty_Directory`, and `Form_Entry` logs.
  - Normalizes data anomalies (such as `"Intrenal"` / `"external"` category casing/typos, leading/trailing spaces in faculty names, and missing email/college fields).
  - Replicates all 19 duty-specific claim sheets (`Chief_Superintendent`, `Internal_Hall_Supdt`, `External_Hall_Supdt`, `QP_Scrutiny_External`, etc.).
  - Generates **Part A (Category-Wise Remuneration Abstract with Variance Checks)** and **Part B (Faculty-Wise Consolidated NEFT Payout Statements)** for both Internal Faculty and External Examiners.
- **Data Integrity & Audit Validator (`app/validator.py`)**:
  - Detects duplicate duty assignments (same faculty, date, and session).
  - Flags unmatched faculty names not present in `Master_Faculty_Directory`.
  - Validates bank account numbers and IFSC codes prior to NEFT disbursement.
- **Multi-Sheet Excel & NEFT CSV Exporter (`app/exporter.py`)**:
  - Exports a consolidated Excel report and bank-ready NEFT payout CSVs.
- **Interactive Streamlit Dashboard (`streamlit_app.py`)**:
  - Upload any session's `.xlsx` claim workbook, log new daily examination duties via a web form, inspect variance checks, audit bank details, and download consolidated payout files.

## Quick Start

```bash
pip install -r requirements.txt
pytest -v
python cli.py --input data/sample_claims.xlsx --output-dir output/
streamlit run streamlit_app.py
```
