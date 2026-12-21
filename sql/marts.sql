-- Витрина: зарплаты по регионам
CREATE OR REPLACE VIEW salary_by_region AS
SELECT region,
       COUNT(*) AS vacancies,
       ROUND(AVG(salary_min)) AS avg_min,
       MIN(salary_min) AS min_salary,
       MAX(salary_min) AS max_salary
FROM vacancies
GROUP BY region;

-- Витрина: топ компаний по числу вакансий
CREATE OR REPLACE VIEW top_companies AS
SELECT company,
       COUNT(*) AS vacancies,
       ROUND(AVG(salary_min)) AS avg_min
FROM vacancies
GROUP BY company
HAVING COUNT(*) > 1
ORDER BY vacancies DESC;

-- Витрина: зарплаты по занятости
CREATE OR REPLACE VIEW salary_by_employment AS
SELECT employment,
       COUNT(*) AS vacancies,
       ROUND(AVG(salary_min)) AS avg_min
FROM vacancies
GROUP BY employment
ORDER BY vacancies DESC;


-- Справочник регионов
CREATE TABLE IF NOT EXISTS dim_regions (
    region_id SERIAL PRIMARY KEY,
    name TEXT UNIQUE NOT NULL
);

INSERT INTO dim_regions (name)
SELECT DISTINCT region FROM vacancies
ON CONFLICT (name) DO NOTHING;

ALTER TABLE vacancies ADD COLUMN IF NOT EXISTS region_id INT;

UPDATE vacancies v
SET region_id = r.region_id
FROM dim_regions r
WHERE r.name = v.region;
