# Həftə 3 · Fitnes ziyarətlərinin analitikası

Tələbə ID-si **M2026201222** · Generatorun rəqəmli girişi **2026201222**

## Biznes prosesi

Fitnes klubunun üzvləri Binəqədi, Nəsimi və Yasamal filiallarında məşqlərə yazılan ziyarət qeydlərində görünür. Ziyarət sətri üzvü, məşqi, ziyarətin keçirildiyi filialı, tarixi və məşq miqdarını göstərir. Hesablanan gəlir məşq qiymətinin miqdara hasilidir. Üzvün qeydiyyat filialı və üzvlük planı zamanla dəyişə bilər.

**Faktın dənəvərliyi.** `fact_event` cədvəlinin hər sətri `events` faylındakı bir `event_id`-yə uyğun bir ziyarət qeydidir.

## Sxem və yükləmə

Sxemdə dörd ölçü var. `dim_branch` həm ziyarətin baş verdiyi filialı, həm də üzvün qeydiyyat filialını göstərir. `dim_date` tarix aralığındakı bütün günləri əhatə edir. SQLAlchemy-yə ötürülən CSV dəyərləri sorğu parametrləri kimi bağlanır. [Ulduz sxemi](SCHEMA.md) · [DDL](schema.sql) · [Yükləmə kodu](load.py)

| Cədvəl | Sətir sayı |
| --- | ---: |
| `dim_branch` | 3 |
| `dim_date` | 332 |
| `dim_item` | 300 |
| `dim_person` | 851 |
| `fact_event` | 25 000 |

Mənbədə 800 üzv və 62 dəyişiklik sətri var. Dəyişikliklərdən sonra 800 cari və 51 bağlanmış üzv versiyası mövcuddur. `dim_date` 2026-01-01-dən 2026-11-28-dək doldurulub.

## SCD tip 2

Hər versiya `[valid_from, valid_to)` intervalında qüvvədədir. Cari versiyanın `valid_to` dəyəri `NULL`-dır. Ziyarət gününə uyğun gələn `person_sk` fakta yazılır. Eyni üzv üçün eyni tarixdə bir neçə mənbə sətri varsa, CSV-dəki son sətrin vəziyyəti götürülür. Filial və plan dəyişməyəndə əlavə versiya açılmır.

Ən çox dəyişən üzv iki faktiki dəyişikliklə `576`-dır. Bərabərlik halında ən kiçik `person_id` seçilir. [SQL](queries/00_scd_history.sql) · [Nəticə](results/00_scd_history.csv)

| `person_id` | `person_sk` | Filial | Plan | Başlanğıc | Son | Cari |
| ---: | ---: | --- | --- | --- | --- | --- |
| 576 | 611 | Nəsimi | standart | 2026-01-01 | 2026-06-01 | Xeyr |
| 576 | 612 | Nəsimi | premium | 2026-06-01 | 2026-10-01 | Xeyr |
| 576 | 613 | Binəqədi | premium | 2026-10-01 | `NULL` | Bəli |

## Analitik sorğular

### A. Filial üzrə aylıq ziyarət sayı və gəlir

CTE ziyarətin baş verdiyi filial və ay üzrə sətir sayını və gəlir cəmini hesablayır. [SQL](queries/01_monthly_branch.sql) · [33 sətirlik nəticə](results/01_monthly_branch.csv)

| Filial | Ay | Ziyarət sayı | Gəlir |
| --- | --- | ---: | ---: |
| Binəqədi | 2026-01 | 734 | 41 381,25 |
| Nəsimi | 2026-01 | 749 | 41 390,66 |
| Yasamal | 2026-01 | 760 | 43 281,70 |

### B. Hər ayın ilk üç məşq sırası

Sıralama `SUM(quantity)` ilə aparılır. `DENSE_RANK()` bərabər miqdarları eyni pilləyə qoyur. Buna görə bərabərlik olan aylarda üçdən çox məşq göstərilə bilər. [SQL](queries/02_monthly_top3.sql) · [41 sətirlik nəticə](results/02_monthly_top3.csv)

| Ay | Məşq | Miqdar | Yer |
| --- | --- | ---: | ---: |
| 2026-01 | məşq_275 | 45 | 1 |
| 2026-01 | məşq_288 | 41 | 2 |
| 2026-01 | məşq_51 | 40 | 3 |

### C. Filial üzrə ziyarət sayının aylıq artımı

`LAG()` əvvəlki təqvim ayının ziyarət sayını götürür. Hesablama `(cari − əvvəlki) / əvvəlki × 100` şəklindədir. İlk ayda və əvvəlki say sıfır olduqda faiz `NULL` qalır. [SQL](queries/03_monthly_growth.sql) · [33 sətirlik nəticə](results/03_monthly_growth.csv)

| Filial | Ay | Cari say | Əvvəlki say | Artım |
| --- | --- | ---: | ---: | ---: |
| Binəqədi | 2026-01 | 734 | `NULL` | `NULL` |
| Binəqədi | 2026-02 | 731 | 734 | −0,41% |
| Binəqədi | 2026-03 | 757 | 731 | 3,56% |

### D. İstifadə olunmamış məşqlər

`NOT EXISTS` anti-join sıfır sətir qaytardı. 300 məşqin hamısı ən azı bir ziyarətdə qeydə alınıb. [SQL](queries/04_unused_items.sql) · [Nəticə](results/04_unused_items.csv)

### E. Tarixi və cari üzv filialına görə gəlir

SCD 2 ziyarəti üzvün həmin gün qüvvədə olan qeydiyyat filialına aid edir. SCD 1 baxışı eyni ziyarəti üzvün cari qeydiyyat filialına aid edir. [SQL](queries/05_scd_revenue.sql) · [Nəticə](results/05_scd_revenue.csv)

| Filial | SCD 2 | SCD 1 | Fərq (SCD 1 − SCD 2) |
| --- | ---: | ---: | ---: |
| Binəqədi | 533 423,88 | 533 612,82 | +188,94 |
| Nəsimi | 463 959,01 | 459 933,69 | −4 025,32 |
| Yasamal | 382 241,84 | 386 078,22 | +3 836,38 |
| **Cəm** | **1 379 624,73** | **1 379 624,73** | **0,00** |

SCD 2 keçmiş dövrün filial hesabatına uyğundur. SCD 1 nəticəsi cari filial rəhbərinə öz üzvlərinin ümumi keçmiş gəlirini göstərir.

### F. İndeksdən əvvəl və sonra icra planı

Beş analitik sorğunun hər biri bir isinmə icrasından sonra bir axınla 11 dəfə ölçüldü. İndeksdən əvvəl ən yüksək median aylıq məşq sıralaması sorğusunun idi. `fact_event(item_id)` indeksini əlavə etdikdən sonra həmin sorğu eyni üsulla ölçüldü. [Ölçmələr](results/benchmark.csv) · [SQL](results/benchmark.sql)

| Ölçü | Əvvəl | Sonra |
| --- | ---: | ---: |
| 11 icranın medianı | 6,112 ms | 6,586 ms |
| `EXPLAIN ANALYZE` icrası | 5,9 ms | 4,6 ms |
| `fact_event` oxunuşu | `Sequential Scan` | `Sequential Scan` |

Sıralama hesabatı 25 000 fakt sətrini qruplaşdırır və hər iki planda fakt cədvəli ardıcıl oxunur. İndekslə median sürətlənmə müşahidə edilmədi. [Əvvəlki plan](results/explain_before.txt) · [Sonrakı plan](results/explain_after.txt)

## Parametrli filial axtarışı

`WHERE b.branch_name = :branch_name` ifadəsinə giriş ayrıca parametr kimi verilir. Adi girişlə bir filial və 8 339 ziyarət tapılıb. Dırnaqlı və boş girişlər də icra olunub və hər ikisi sıfır uyğun filial qaytarıb. [SQL](queries/06_branch_lookup.sql) · [Python](branch_lookup.py) · [Nəticə](results/branch_lookup.csv)

| Giriş | Uyğun filial | Ziyarət sayı |
| --- | ---: | ---: |
| `Nəsimi` | 1 | 8 339 |
| `Nəsimi'nin` | 0 | 0 |
| Boş sətir | 0 | 0 |

## Sınaqdan keçirilən üsullar

- `generate_series` verilənlərdəki minimum və maksimum tarix arasında 332 günü bir `INSERT … SELECT` ilə yaradır.
- `QUALIFY` sıralama hesablanandan sonra ilk üç pillənin sətirlərini eyni `SELECT` daxilində süzür.
- Mermaid-də fakt ilə ölçülərin açar əlaqələri və filial ölçüsünün iki rolu göstərilib. [Sxem](SCHEMA.md)
