# Həftə 3 · Fitnes ziyarətlərinin analitikası

Layihə **M2026201222** tələbə ID-si üçün hazırlanıb. Generator tam ədəd qəbul etdiyi üçün rəqəmli hissə `2026201222` kimi ötürülür. Fərdi dörd CSV `data/raw/` qovluğundadır.

## Lokal icra

Python 3.12 və ya daha yeni versiya ilə layihənin kökündə icra et.

```powershell
python -m pip install -r requirements.txt
python gen_w3.py 2026201222 data/raw
python load.py 2026201222
python analyze.py --output data/live-results
python branch_lookup.py "Nəsimi"
```

Son icranın nəticələri `data/live-results/` qovluğuna yazılır. Hesabatda istinad edilən ölçmələr və nəticələr `results/` qovluğunda saxlanır. İcra vaxtı kompüterə və cari iş yükünə görə dəyişə bilər.

## Materiallar

- [Hesabat və nəticələr](REPORT.md)
- [Ulduz sxemi](SCHEMA.md)
- [Qərar jurnalı](DECISIONS.md)
- [SQL sorğuları](queries/)
- [Ekran görüntüsü üçün icra əmri](screenshots/README.md)
