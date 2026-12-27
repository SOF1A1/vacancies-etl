-- Таблица фактов: одна строка = одна вакансия (данные как пришли из API, плюс ссылки на справочники)
CREATE TABLE IF NOT EXISTS vacancies (
    id         TEXT PRIMARY KEY,   -- id вакансии из API
    job_name   TEXT,
    company    TEXT,               -- текстовая копия (осталась от staging)
    region     TEXT,               -- текстовая копия
    salary_min INT,
    salary_max INT,
    currency   TEXT,
    employment TEXT,
    schedule   TEXT,
    created_at TEXT,               -- дата создания вакансии (текст, YYYY-MM-DD)
    url        TEXT
);
