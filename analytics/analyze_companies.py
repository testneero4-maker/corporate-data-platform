from pathlib import Path
import duckdb

con = duckdb.connect()

con.execute("""
    CREATE VIEW companies AS
    SELECT *
    FROM read_csv_auto('data/raw/companies.csv')""")

print("Данные подключены")

query = """SELECT
    city,
    COUNT(*) AS company_count,
    SUM(employees) AS total_employees,
    ROUND(AVG(employees), 2) AS avg_employees,
    MAX(employees) AS max_employees
FROM companies
GROUP BY city
ORDER BY total_employees DESC"""
result = con.execute(query).fetchdf()
print("\nИтоговый аналитический отчет:")
print(result.to_string(index=False))

output_dir = Path("analytics/reports")
output_dir.mkdir(parents=True, exist_ok=True)
output_file = (output_dir / "city_analytics.csv")
result.to_csv(output_file, index=False, encoding="utf-8-sig",)
print(f"\nОтчет сохранен: {output_file}")

query = """SELECT
    COUNT(*) AS company_count,
    SUM(employees) AS total_employees,
    ROUND(AVG(employees), 2) AS avg_employees,
    MAX(employees) AS max_employees,
    MIN(employees) AS min_employees
FROM companies"""
result = con.execute(query).fetchdf()
print("\nОбщие показатели:")
print(result.to_string(index=False))

query = """SELECT
    city,
    COUNT(*) AS company_count,
    SUM(employees) AS total_employees,
    ROUND(AVG(employees), 2) AS avg_employees
FROM companies
GROUP BY city
ORDER BY total_employees DESC"""
result = con.execute(query).fetchdf()
print("\nАнализ по городам:")
print(result.to_string(index=False))

query = """SELECT
    industry,
    COUNT(*) AS company_count,
    SUM(employees) AS total_employees,
    ROUND(AVG(employees), 2) AS avg_employees
FROM companies
GROUP BY industry
ORDER BY total_employees DESC"""
result = con.execute(query).fetchdf()
print("\nАнализ по отраслям:")
print(result.to_string(index=False))

query = """SELECT
    city,
    COUNT(*) AS company_count,
    SUM(employees) AS total_employees
FROM companies
GROUP BY city
HAVING SUM(employees) >= 300
ORDER BY total_employees DESC"""
result = con.execute(query).fetchdf()
print("\nКрупные компании:")
print(result.to_string(index=False))

# Аналитическая задача: ответы руководству
questions = {
    "1. Отрасль с наибольшим количеством организаций": """SELECT
    industry,
    COUNT(*) AS company_count
FROM companies
GROUP BY industry
HAVING COUNT(*) = (
    SELECT MAX(cnt)
    FROM (SELECT COUNT(*) AS cnt FROM companies GROUP BY industry)
)
ORDER BY industry""",
    "2. Город с наибольшим количеством сотрудников": """SELECT
    city,
    SUM(employees) AS total_employees
FROM companies
GROUP BY city
ORDER BY total_employees DESC
LIMIT 1""",
    "3. Крупнейшая организация по численности персонала": """SELECT
    name,
    industry,
    city,
    employees
FROM companies
ORDER BY employees DESC
LIMIT 1""",
    "4. Города, имеющие не менее двух организаций": """SELECT
    city,
    COUNT(*) AS company_count
FROM companies
GROUP BY city
HAVING COUNT(*) >= 2
ORDER BY company_count DESC""",
    "5. Отрасль с максимальной средней численностью сотрудников": """SELECT
    industry,
    ROUND(AVG(employees), 2) AS avg_employees
FROM companies
GROUP BY industry
ORDER BY avg_employees DESC
LIMIT 1""",
}
for title, question_query in questions.items():
    answer = con.execute(question_query).fetchdf()
    print(f"\n{title}:")
    print(answer.to_string(index=False))

con.close()
