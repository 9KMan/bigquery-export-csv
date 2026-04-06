"""Export a BigQuery table (or query result) to CSV and email it."""
import argparse
import csv
import io
import os
import smtplib
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEAlternative
from email.mime.text import MIMEText
from pathlib import Path

from google.cloud import bigquery


# ── BigQuery ────────────────────────────────────────────────────────────────


def export_table_to_csv(
    project_id: str,
    dataset_id: str,
    table_id: str,
    output_path: str,
    query: str | None = None,
) -> Path:
    """Export a BigQuery table (or custom query) to a CSV file."""
    client = bigquery.Client(project=project_id)

    if query:
        job = client.query(query)
    else:
        job = client.query(f"SELECT * FROM `{project_id}.{dataset_id}.{table_id}`")

    df = job.result().to_dataframe()
    path = Path(output_path)
    df.to_csv(path, index=False)
    print(f"Exported {len(df):,} rows → {path}")
    return path


# ── Email ──────────────────────────────────────────────────────────────────


def send_csv_via_email(
    csv_path: Path,
    to_email: str,
    from_email: str,
    subject: str = "BigQuery Export",
    body_text: str = "Please find the requested data export attached.",
    smtp_host: str = "smtp.gmail.com",
    smtp_port: int = 587,
    smtp_user: str | None = None,
    smtp_password: str | None = None,
) -> None:
    """Send the CSV as an email attachment via SMTP."""
    if smtp_user is None:
        smtp_user = os.environ.get("SMTP_USER", "")
    if smtp_password is None:
        smtp_password = os.environ.get("SMTP_PASSWORD", "")

    msg = MIMEMultipart()
    msg["Subject"] = subject
    msg["From"] = from_email
    msg["To"] = to_email

    msg.attach(MIMEText(body_text))

    csv_bytes = csv_path.read_bytes()
    attachment = MIMEApplication(csv_bytes, _subtype="csv")
    attachment.add_header(
        "Content-Disposition",
        "attachment",
        filename=f"{csv_path.name}",
    )
    msg.attach(attachment)

    with smtplib.SMTP(smtp_host, smtp_port) as server:
        server.starttls()
        server.login(smtp_user, smtp_password)
        server.sendmail(from_email, [to_email], msg.as_string())

    print(f"Email sent → {to_email}")


# ── Main ─────────────────────────────────────────────────────────────────────


def main():
    parser = argparse.ArgumentParser(description="BigQuery → CSV → Email")
    parser.add_argument("--project", required=True, help="GCP project ID")
    parser.add_argument("--dataset", help="Dataset ID (mutually exclusive with --query)")
    parser.add_argument("--table", help="Table ID (used with --dataset)")
    parser.add_argument("--query", help="Custom SQL query (mutually exclusive with --dataset/--table)")
    parser.add_argument("--output", default="output/export.csv", help="Output CSV path")
    parser.add_argument("--to", required=True, help="Destination email address")
    parser.add_argument("--from-email", required=True, help="Sender email address")
    parser.add_argument("--subject", default="BigQuery Export", help="Email subject")
    parser.add_argument("--body", default="Please find the requested data export attached.", help="Email body text")
    args = parser.parse_args()

    csv_path = export_table_to_csv(
        project_id=args.project,
        dataset_id=args.dataset,
        table_id=args.table,
        query=args.query,
        output_path=args.output,
    )

    send_csv_via_email(
        csv_path=csv_path,
        to_email=args.to,
        from_email=args.from_email,
        subject=args.subject,
        body_text=args.body,
    )


if __name__ == "__main__":
    main()
