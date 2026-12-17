import glob
import json
import pg8000.native

con = pg8000.native.Connection(
    "postgres", host="localhost", port=5432,
    password="pass", database="postgres",
)

for path in glob.glob("data/raw/*.json"):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    for item in data["results"]["vacancies"]:
        v = item["vacancy"]
        con.run(
            "INSERT INTO vacancies "
            "(id, job_name, company, region, salary_min, salary_max, "
            " currency, employment, schedule, created_at, url) "
            "VALUES "
            "(:id, :job_name, :company, :region, :salary_min, :salary_max, "
            " :currency, :employment, :schedule, :created_at, :url)"
            "ON CONFLICT (id) DO NOTHING",
            id=v["id"],
            job_name=v["job-name"],
            company=v["company"]["name"],
            region=v["region"]["name"],
            salary_min=v["salary_min"] or None,
            salary_max=v["salary_max"] or None,
            currency=v["currency"],
            employment=v.get("employment"),
            schedule=v.get("schedule"),
            created_at=v["creation-date"],
            url=v["vac_url"],
        )