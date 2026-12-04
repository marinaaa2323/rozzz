# ER diagram

```mermaid
erDiagram
    USER {
        int id PK
        string email UK
        string password_hash
        string full_name
        enum role
        datetime created_at
    }

    RESOURCE {
        int id PK
        int owner_id FK
        enum type
        string title
        text description
        text photos_json
        decimal hourly_price
        boolean is_active
        datetime created_at
    }

    BOOKING {
        int id PK
        int resource_id FK
        int client_id FK
        datetime start_time
        datetime end_time
        enum status
        datetime created_at
    }

    REVIEW {
        int id PK
        int resource_id FK
        int client_id FK
        int booking_id FK
        int rating
        text comment
        float sentiment_score
        datetime created_at
    }

    USER ||--o{ RESOURCE : owns
    USER ||--o{ BOOKING : creates
    RESOURCE ||--o{ BOOKING : receives
    USER ||--o{ REVIEW : writes
    RESOURCE ||--o{ REVIEW : receives
    BOOKING ||--o| REVIEW : can_have
```
