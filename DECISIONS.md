# Qərar jurnalı

| Qərar | Seçim | Baxılan alternativ | Səbəb |
| --- | --- | --- | --- |
| Faktın dənəvərliyi | Bir `event_id` üçün bir fakt sətri | Aylıq filial yekununu fakt kimi saxlamaq | Hadisə sətri məşq üzrə sıralamanı, dəqiq tarixi və üzvün aid olduğu SCD versiyasını qoruyur. |
| Üzvün açarı | Ölçüdə `person_sk`, mənbə identifikatoru kimi `person_id` | Faktı `person_id` ilə bağlamaq | Bir üzvün bir neçə versiyası ola bilər. Surroqat açar faktı məhz bir versiyaya bağlayır. |
| Üzv tarixçəsi | Yarıaçıq tarix intervalı ilə SCD tip 2 | SCD tip 1 və dəyərlərin üzərindən yazmaq | Tarixi hesabatda hadisə günündə qüvvədə olan filial və plan saxlanılır. Cari baxış üçün aktiv versiya ayrıca seçilə bilir. |
| Ziyarət və üzv filialı | İki ayrı filial rolu | Hər iki hesablamanı ziyarət filialı ilə aparmaq | Məkan üzrə iş yükü ziyarət filialından, üzv portfeli üzrə gəlir qeydiyyat filialından hesablanır. |
| Sıralama | `DENSE_RANK()` və ilk üç fərqli miqdar | `ROW_NUMBER()` və dəqiq üç element | Eyni miqdarda istifadə olunan məşqlər eyni yeri tutur və bərabərlik zamanı hər ikisi göstərilir. |
