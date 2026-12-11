import requests
import json

url = 'https://opendata.trudvsem.ru/api/v1/vacancies'

params = {'limit': 20,'offset': 0}
headers = {'User-agent':'vacancies-etl/1.0'}

for offset in range(0, 100, 20):
    params["offset"] = offset
    response = requests.get(url, params=params, headers=headers, timeout=30)
    data = response.json()
    print(offset, len(data["results"]["vacancies"]))

    if response.status_code != 200:
        print(offset,"ошибка",response.status_code)
        continue

    filename = f"data/raw/vacancies_offset_{offset}.json"
    with open(filename,"w",encoding="utf-8") as f:
        json.dump(data,f,ensure_ascii=False, indent=2)

    print(offset, len(data["results"]["vacancies"]), "->", filename)



