import requests
import json

url = 'https://opendata.trudvsem.ru/api/v1/vacancies'

params = {'limit': 100,'offset': 0}
headers = {'User-agent':'vacancies-etl/1.0'}

response = requests.get(url,params = params, headers = headers, timeout= 30)

print(response.url)
print(response.status_code)

data = response.json()
print(data["meta"])
print(data.keys())
print(data["results"].keys())

v = data["results"]["vacancies"][0]["vacancy"]
print(v.keys())

print(v["job-name"])
print(v["company"]["name"])
print(v["region"])
print(v["salary_min"], v["salary_max"], v["currency"])

no_region = 0
for item in data["results"]["vacancies"]:
    if not item["vacancy"]["region"]["name"]:
        no_region += 1
print(no_region)

no_salary = 0
for item in data["results"]["vacancies"]:
    v = item["vacancy"]
    if v["salary_min"] is None:
        no_salary += 1
print(no_salary)

with open("data/raw/vacancies_offset_0.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)