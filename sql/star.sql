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