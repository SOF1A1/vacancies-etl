import requests
url = 'https://opendata.trudvsem.ru/api/v1/vacancies'
params = {'limit': 100,'offset': 0}
headers = {'User-agent':'vacancies-etl/1.0'}
response = requests.get(url,params = params, headers = headers, timeout= 30)
print(response.url)
print(response.status_code)
data = response.json()
print(data["meta"])