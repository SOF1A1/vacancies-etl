# Вакансии «Работа России» → Postgres

## Что это

ETL-проект: забирает вакансии с открытого API «Работа России», сохраняет сырые ответы
в JSON, загружает их в PostgreSQL, чистит, строит модель «звезда» и витрины (VIEW).

Итоговые витрины: `salary_by_region`, `top_companies`, `salary_by_employment`.

## Схема

```
   opendata.trudvsem.ru  (API «Работа России»)
              │  запрос + response.json()
              │  [extract.py, pagination.py]
              ▼
   data/raw/vacancies_offset_0..80.json     ← RAW (сырое, как пришло)
              │  json.load → pg8000 → INSERT
              │  [load.py]
              ▼
   Postgres: vacancies                        ← STAGING (грузим как есть)
              │  UPDATE / ALTER / чистка
              ├──► dim_regions   ◄── FK ── vacancies.region_id
              ├──► dim_companies ◄── FK ── vacancies.company_id
              ├──► dim_dates     ◄── FK ── vacancies.date_id
              │  [sql/star.sql]
              │  CREATE VIEW
              │  [sql/marts.sql]
              ▼
   salary_by_region · top_companies · salary_by_employment
                                              ← MART (витрины, VIEW)
              │  SELECT
              ▼
   DBeaver / psql
```

## Стек

Python 3.12, requests, pg8000, PostgreSQL 16 (Docker), SQL (DDL/DML), git.

## Файлы

| Файл | Что делает |
|---|---|
| `extract.py` | один запрос к API, разбор ответа, профилирование полей |
| `pagination.py` | цикл по страницам (`offset` 0..80, `limit` 20) → `data/raw/*.json` |
| `load.py` | читает JSON (`glob` + `json.load`), `INSERT` в `vacancies`, заполняет ссылки `region_id`/`company_id` |
| `sql/schema.sql` | таблица фактов `vacancies` |
| `sql/star.sql` | справочники `dim_regions`, `dim_companies`, `dim_dates` + `FOREIGN KEY` |
| `sql/marts.sql` | витрины (`VIEW`) для анализа |

## Как запустить

```bash
# 1. База в Docker
docker run --name vacancies-db -e POSTGRES_PASSWORD=pass -p 5432:5432 -d postgres:16
# при повторном запуске
docker start vacancies-db

# 2. Структура базы: таблица, справочники, витрины
docker exec -i vacancies-db psql -U postgres < sql/schema.sql
docker exec -i vacancies-db psql -U postgres < sql/star.sql
docker exec -i vacancies-db psql -U postgres < sql/marts.sql

# 3. Данные: API → JSON → Postgres
py pagination.py     # 5 файлов по 20 вакансий в data/raw/
py load.py           # JSON → таблица vacancies

# 4. Проверка
docker exec -it vacancies-db psql -U postgres -c "SELECT count(*) FROM vacancies;"
```

Сырые ответы API (`data/raw/`) в git не хранятся — они в `.gitignore`. В репозитории только код.

## Проблемы и решения

- **API ломался на большой странице.** `limit=100` со смещением (`offset > 0`) отдавал HTTP 500.
  Обошли через `limit=20`: 5 страниц = 100 вакансий.
- **Нули вместо «нет данных».** В части вакансий зарплата приходила как `0`, и это занижало
  средние по региону и компании. Заменили `0 → NULL`, теперь `AVG`/`MIN` такие строки пропускают.
- **Дубли при повторной загрузке.** Без защиты второй запуск `load.py` добавлял те же строки
  (получалось 102 вместо 100). Добавили `PRIMARY KEY (id)` + `ON CONFLICT (id) DO NOTHING` —
  загрузка стала идемпотентной.
- **Модель «звезда».** Названия регионов, компаний и даты вынесли в справочники
  `dim_regions`, `dim_companies`, `dim_dates`, а в `vacancies` оставили только числовые ссылки.
  Так текст не дублируется в каждой строке. Связи защищены `FOREIGN KEY`, чтобы не появлялись
  вакансии со ссылкой на несуществующий регион/компанию.
- **Нормализация валюты.** В API валюта приходит строкой `«руб.»` — привели к `RUB`
  (`UPDATE ... WHERE currency LIKE '%руб%'`).

## Ограничения

- Собраны данные только **100 первых вакансий** сайта; по этой выборке нельзя судить обо всём
  рынке труда, представленном на сайте.
- У **55 из 100** вакансий не заполнено поле `employment`, поэтому витрина
  `salary_by_employment` описывает только те 45 вакансий, где данные есть.
- Числа в витринах — срез на момент загрузки; повторный запуск даст другой набор вакансий.

## Статус

В разработке: следующий шаг — расписание (Airflow), чтобы `pagination.py` + `load.py`
запускались автоматически.
