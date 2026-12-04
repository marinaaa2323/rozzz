# Етап 4: індекси та зовнішні інтеграції

## Вузьке місце

Запит пошуку бронювань за конкретним ресурсом і часом проходив повний перегляд таблиці:

```sql
EXPLAIN QUERY PLAN
SELECT id, resource_id, start_time, status
FROM bookings
WHERE resource_id = 1
  AND start_time >= '2026-12-04'
  AND status != 'cancelled';
```

До індексу SQLite демонстрував повний перегляд таблиці (`SCAN bookings`).
Після міграції застосовано індекс:

```text
ix_bookings_resource_time_status (resource_id, start_time, status)
```

План після індексації використовує `SEARCH bookings USING INDEX ix_bookings_resource_time_status`.

## Фонові задачі

Нагадування виконується через `FastAPI BackgroundTasks` після формування HTTP-відповіді.
Зовнішній брокер не потрібен.

## Зовнішній сервіс

Для курсів валют використано REST API Frankfurter із:

- timeout 3 секунди;
- обробкою timeout/HTTP-помилок;
- HTTP 503 для клієнта при недоступності сервісу;
- простим in-memory кешем на 300 секунд.
