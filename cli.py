"""Command-Line Interface for End Semester Examination Claim Processing."""

import argparse
from app.engine import ClaimProcessor
from app.exporter import export_all_reports
from app.validator import run_audit_checks


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Process End Semester Examination Claims & Generate NEFT Payout Reports."
    )
    parser.add_argument("--input", "-i", default="data/sample_claims.xlsx", help="Path to input Excel workbook")
    parser.add_argument("--output-dir", "-o", default="output", help="Directory where reports will be saved")
    args = parser.parse_args()

    processor = ClaimProcessor(args.input)
    int_abs = processor.get_consolidated_abstract("Internal")
    ext_abs = processor.get_consolidated_abstract("External")

    print("=== INTERNAL REMUNERATION ABSTRACT (PART A) ===")
    print(int_abs.to_string(index=False))
    print(f"Total Internal Payout: INR {int_abs['Form_Entry_Total'].sum():,.2f}\n")

    print("=== EXTERNAL REMUNERATION ABSTRACT (PART A) ===")
    print(ext_abs.to_string(index=False))
    print(f"Total External Payout: INR {ext_abs['Form_Entry_Total'].sum():,.2f}\n")

    audits = run_audit_checks(processor)
    print("=== AUDIT SUMMARY ===")
    for check_name, df_issues in audits.items():
        print(f"- {check_name}: {len(df_issues)} issue(s) found")

    exported = export_all_reports(processor, args.output_dir)
    print("\n=== EXPORTED FILES ===")
    for label, path in exported.items():
        print(f"- {label}: {path}")


if __name__ == "__main__":
    main()
