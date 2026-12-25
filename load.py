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
con.run ("""INSERT INTO dim_regions(name)
            SELECT DISTINCT region FROM vacancies
            ON CONFLICT (name) DO NOTHING""")
con.run ("""UPDATE vacancies v
            SET region_id = r.region_id
            FROM dim_regions r
            WHERE r.name = v.region AND v.region_id is NULL""")

con.run ("""INSERT INTO dim_vacancies(name)
            SELECT DISTINCT company FROM vacancies
            ON CONFLICT (name) DO NOTHING""")
con.run ("""UPDATE vacancies v
            SET company_id = c.company_id
            FROM dim_companies c
            WHERE r.name = v.company AND v.rcompany_id is NULL""")