CREATE TABLE IF NOT EXISTS dim_companies
(company_id SERIAL PRIMARY KEY, 
name TEXT UNIQUE NOT NULL);

INSERT INTO dim_companies(name)
SELECT DISTINCT company FROM vacancies
ON CONFLCIT (name) DO NOTHING;

ALTER TABLE vacancies ADD COLUMN IF NOT EXISTS company_id INT;

UPDATE vacancies v
SET company_id = c.company_id
FROM dim_companies c
WHERE c.name = v.company;

ALTER TABLE vacancies
  ADD CONSTRAINT fk_vacancies_region
    FOREIGN KEY (region_id) REFERENCES dim_regions(region_id),
  ADD CONSTRAINT fk_vacancies_company
    FOREIGN KEY (company_id) REFERENCES dim_companies(company_id);

CREATE TABLE IF NOT EXISTS dim_dates
(date_id DATE PRIMARY KEY, year INT, month INT, day INT);

INSERT INTO dim_dates(date_id, year, month, day)
SELECT DISTINCT
       created_at::date,
       EXTRACT(YEAR  FROM created_at::date)::int,
       EXTRACT(MONTH FROM created_at::date)::int,
       EXTRACT(DAY   FROM created_at::date)::int
       FROM vacancies
ON CONFLICT (date_id) do nothing;

ALTER TABLE vacancies ADD COLUMN IF NOT EXISTS date_id DATE;

UPDATE vacancies
SET date_id = created_at::date
WHERE date_id is NULL;

ALTER TABLE vacancies
  ADD CONSTRAINT fr_vacancies_date
    FOREIGN KEY (date_id) REFERENCES dim_dates(date_id);