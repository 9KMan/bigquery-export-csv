# BigQuery Dataset Export to CSV and Email

Google Cloud BigQuery → CSV export → Email attachment.

## Setup

```bash
# 1. Install dependencies
pip install google-cloud-bigquery google-auth

# 2. Authenticate (Application Default Credentials)
gcloud auth application-default login
# OR set the service account key
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account.json"
```

## Usage

```bash
# Table export (full table)
python run_export.py \
  --project my-gcp-project \
  --dataset my_dataset \
  --table my_table \
  --output output/data.csv \
  --to client@example.com \
  --from-email your-email@gmail.com

# Custom query export
python run_export.py \
  --project my-gcp-project \
  --query "SELECT * FROM \`project.dataset.table\` WHERE date >= '2024-01-01'" \
  --output output/data.csv \
  --to client@example.com \
  --from-email your-email@gmail.com
```

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `GOOGLE_APPLICATION_CREDENTIALS` | Yes (GCP) | Path to service account JSON |
| `SMTP_USER` | Yes | Gmail address for sending |
| `SMTP_PASSWORD` | Yes | Gmail app password |

## Gmail App Password Setup

1. Enable 2FA on your Google account
2. Go to → https://myaccount.google.com/apppasswords
3. Generate an app password for "Mail"
4. Set `SMTP_USER` = your Gmail, `SMTP_PASSWORD` = the app password

## Demo (without BigQuery credentials)

```bash
# Generate a dummy CSV to test the email flow
python -c "
import csv, pathlib
path = pathlib.Path('output/demo_export.csv')
path.parent.mkdir(exist_ok=True)
with open(path, 'w') as f:
    w = csv.writer(f)
    w.writerow(['id','name','email','amount'])
    for i in range(1, 51):
        w.writerow([i, f'Customer {i}', f'cust{i}@example.com', f'\${i*10:.2f}'])
print('Demo CSV created')
"
```
