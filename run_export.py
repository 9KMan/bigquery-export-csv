"""Run the BigQuery export + email pipeline."""
from src.bigquery_export import export_table_to_csv, send_csv_via_email


PROJECT = "your-gcp-project-id"
DATASET = "your_dataset"
TABLE = "your_table"
OUTPUT = "output/export.csv"
QUERY = None  # OR a custom SQL string like "SELECT * FROM `project.dataset.table` LIMIT 100"

TO_EMAIL = "client@example.com"
FROM_EMAIL = "your-email@gmail.com"


def run():
    csv_path = export_table_to_csv(
        project_id=PROJECT,
        dataset_id=DATASET,
        table_id=TABLE,
        query=QUERY,
        output_path=OUTPUT,
    )

    send_csv_via_email(
        csv_path=csv_path,
        to_email=TO_EMAIL,
        from_email=FROM_EMAIL,
        subject="Your BigQuery Data Export",
    )


if __name__ == "__main__":
    run()
