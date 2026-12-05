import os
from getpass import getpass
from pathlib import Path
import boto3
import duckdb
from botocore.config import Config

access_key = os.getenv("RUSTFS_ACCESS_KEY")
secret_key = os.getenv("RUSTFS_SECRET_KEY")

if not access_key:
    access_key = input("RustFS Access Key: ")
if not secret_key:
    secret_key = getpass("RustFS Secret Key: ")

client = boto3.client(
    "s3",
    endpoint_url="http://localhost:9000",
    aws_access_key_id=access_key,
    aws_secret_access_key=secret_key,
    region_name="us-east-1",
    config=Config(
        s3={"addressing_style": "path"}
    ),)

output = Path("data/processed/companies_by_city.csv")
output.parent.mkdir(parents=True, exist_ok=True)
raw_output = output.parent / "companies_raw.csv"

# Скачивание объектов из RustFS
client.download_file("corporate-processed", "reports/companies_by_city.csv", str(output))
print(f"Скачано: corporate-processed/reports/companies_by_city.csv -> {output}")
client.download_file("corporate-raw", "companies/companies.csv", str(raw_output))
print(f"Скачано: corporate-raw/companies/companies.csv -> {raw_output}")

# Анализ локальных копий с помощью DuckDB
con = duckdb.connect()

result = con.execute(f"""SELECT *
FROM read_csv_auto('{raw_output.as_posix()}')""").fetchdf()
print("\nДанные из RAW:")
print(result.to_string(index=False))

result = con.execute(f"""SELECT
    city,
    COUNT(*) AS company_count,
    SUM(employees) AS total_employees
FROM read_csv_auto('{raw_output.as_posix()}')
GROUP BY city
ORDER BY total_employees DESC""").fetchdf()
print("\nАнализ RAW по городам:")
print(result.to_string(index=False))

result = con.execute(f"""SELECT *
FROM read_csv_auto('{output.as_posix()}')""").fetchdf()
print("\nДанные из PROCESSED:")
print(result.to_string(index=False))

raw_structure = con.execute(f"""
DESCRIBE SELECT *
FROM read_csv_auto('{raw_output.as_posix()}')
""").fetchdf()
print("\nСтруктура RAW:")
print(raw_structure.to_string(index=False))

processed_structure = con.execute(f"""
DESCRIBE SELECT *
FROM read_csv_auto('{output.as_posix()}')
""").fetchdf()
print("\nСтруктура PROCESSED:")
print(processed_structure.to_string(index=False))

con.close()
