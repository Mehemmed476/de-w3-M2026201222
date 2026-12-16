CREATE TABLE dim_branch (
    branch_id INTEGER PRIMARY KEY,
    branch_name VARCHAR NOT NULL UNIQUE
);

CREATE TABLE dim_person (
    person_sk INTEGER PRIMARY KEY,
    person_id INTEGER NOT NULL,
    name VARCHAR NOT NULL,
    branch_id INTEGER NOT NULL REFERENCES dim_branch (branch_id),
    plan VARCHAR NOT NULL CHECK (plan IN ('standart', 'premium')),
    valid_from DATE NOT NULL,
    valid_to DATE,
    is_current BOOLEAN NOT NULL,
    UNIQUE (person_id, valid_from),
    CHECK (valid_to IS NULL OR valid_to > valid_from),
    CHECK (is_current = (valid_to IS NULL))
);

CREATE TABLE dim_item (
    item_id INTEGER PRIMARY KEY,
    title VARCHAR NOT NULL,
    category VARCHAR NOT NULL CHECK (category IN ('A', 'B', 'C', 'D')),
    price DECIMAL(9, 2) NOT NULL CHECK (price >= 0)
);

CREATE TABLE dim_date (
    date_day DATE PRIMARY KEY,
    month_start DATE NOT NULL,
    calendar_year SMALLINT NOT NULL,
    calendar_month SMALLINT NOT NULL CHECK (calendar_month BETWEEN 1 AND 12)
);

CREATE TABLE fact_event (
    event_id INTEGER PRIMARY KEY,
    person_sk INTEGER NOT NULL REFERENCES dim_person (person_sk),
    item_id INTEGER NOT NULL REFERENCES dim_item (item_id),
    event_branch_id INTEGER NOT NULL REFERENCES dim_branch (branch_id),
    event_date DATE NOT NULL REFERENCES dim_date (date_day),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price DECIMAL(9, 2) NOT NULL CHECK (unit_price >= 0),
    revenue DECIMAL(14, 2) NOT NULL CHECK (revenue = quantity * unit_price)
);
