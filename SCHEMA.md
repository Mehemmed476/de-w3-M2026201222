# Fitnes ziyarətlərinin ulduz sxemi

```mermaid
erDiagram
    DIM_BRANCH ||--o{ FACT_EVENT : "ziyarətin filialı"
    DIM_BRANCH ||--o{ DIM_PERSON : "üzvün qeydiyyat filialı"
    DIM_PERSON ||--o{ FACT_EVENT : "hadisə günündə aktiv versiya"
    DIM_ITEM ||--o{ FACT_EVENT : "məşq"
    DIM_DATE ||--o{ FACT_EVENT : "ziyarət tarixi"

    FACT_EVENT {
        int event_id PK
        int person_sk FK
        int item_id FK
        int event_branch_id FK
        date event_date FK
        int quantity
        decimal unit_price
        decimal revenue
    }
    DIM_PERSON {
        int person_sk PK
        int person_id "mənbə açarı"
        string name
        int branch_id FK
        string plan
        date valid_from
        date valid_to
        boolean is_current
    }
    DIM_BRANCH {
        int branch_id PK
        string branch_name UK
    }
    DIM_ITEM {
        int item_id PK
        string title
        string category
        decimal price
    }
    DIM_DATE {
        date date_day PK
        date month_start
        int calendar_year
        int calendar_month
    }
```

Faktın dənəvərliyi `events` faylındakı bir ziyarət sətridir. Eyni filial ölçüsü fakt və üzv ölçüsündə iki fərqli rolda istifadə olunur.
