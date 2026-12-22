# SQL: структура и данные — шпаргалка

## Две группы команд

**Структура (DDL)** — меняют «скелет» таблиц, данные не трогают:
`CREATE`, `ALTER`, `DROP`, `TRUNCATE`

**Данные (DML)** — работают со строками:
`SELECT`, `INSERT`, `UPDATE`, `DELETE`

Мнемоника: **C**reate/**A**lter/**D**rop — про таблицу. **I**nsert/**U**pdate/**D**elete — про строки.

---

## Структура

```sql
-- создать таблицу
CREATE TABLE dim_regions (
    region_id SERIAL PRIMARY KEY,   -- автонумерация + уникальность
    name      TEXT UNIQUE NOT NULL  -- не пусто и не повторяется
);

-- создать, только если ещё нет (можно запускать повторно)
CREATE TABLE IF NOT EXISTS dim_regions (...);

-- добавить колонку
ALTER TABLE vacancies ADD COLUMN IF NOT EXISTS region_id INT;

-- удалить колонку
ALTER TABLE vacancies DROP COLUMN region_id;

-- удалить таблицу целиком (со структурой)
DROP TABLE dim_regions;

-- очистить строки, структуру оставить
TRUNCATE vacancies;
```

## Данные

```sql
-- вставить строки (можно сразу из SELECT)
INSERT INTO dim_regions (name)
SELECT DISTINCT region FROM vacancies
ON CONFLICT (name) DO NOTHING;   -- дубли пропустить

-- изменить существующие строки
UPDATE vacancies
SET currency = 'RUB'
WHERE currency LIKE '%руб%';     -- без WHERE = все строки!

-- удалить строки
DELETE FROM vacancies WHERE salary_min IS NULL;

-- прочитать
SELECT region, COUNT(*) FROM vacancies GROUP BY region;
```

## Ограничения (правила на колонку)

| Правило | Что значит |
|---|---|
| `PRIMARY KEY` | уникально + не NULL, главный ключ строки |
| `UNIQUE` | значения не повторяются |
| `NOT NULL` | пустых значений быть не может |
| `FOREIGN KEY` | значение должно существовать в другой таблице |
| `DEFAULT` | значение по умолчанию |

## Звезда — в трёх строках

1. **Факт** — что произошло (одна строка = одна вакансия): зарплаты, даты, ссылки-номера.
2. **Измерение** — справочник «кто/где/когда»: `dim_regions`, `dim_companies`.
3. В факте храним **номер** (`region_id`), название — только в справочнике, один раз.

```sql
SELECT r.name, COUNT(*), ROUND(AVG(f.salary_min))
FROM vacancies f
JOIN dim_regions r ON f.region_id = r.region_id
GROUP BY r.name;
```

## Частые ошибки

- `UPDATE`/`DELETE` без `WHERE` — меняет/удаляет **всё**;
- `dim_region` ≠ `dim_regions` — имена сравниваются посимвольно;
- повторный запуск `CREATE TABLE` → `42P07 already exists` → `IF NOT EXISTS`;
- повторный `INSERT` → дубли → `ON CONFLICT DO NOTHING`.
