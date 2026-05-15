# Staff LK

Личный кабинет сотрудника, открываемый внутри Битрикс24 как локальное серверное приложение.

## MVP

- Django backend.
- PostgreSQL как целевая БД.
- UI открывается из Битрикс24 через launch URL `/bitrix/app/`.
- Пользователь определяется через Bitrix24 REST/OAuth-контекст.
- Настройки сотрудника хранятся в БД приложения.
- Админ приложения определяется правами Django (`is_staff`), а не правами администратора Битрикс24.

## Docker local run

```bash
docker compose up --build
```

После запуска открыть:

```text
http://127.0.0.1:8000/bitrix/app/
```

Локальный compose включает `ALLOW_DEV_LOGIN=true`, поэтому приложение можно открыть без Битрикс24. База данных в compose — PostgreSQL.

Для создания администратора приложения:

```bash
docker compose exec web python manage.py createsuperuser
```

## Local run without Docker

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e .
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Для локальной проверки без Битрикс24 можно временно включить:

```env
ALLOW_DEV_LOGIN=true
```

После этого открыть:

```text
http://127.0.0.1:8000/bitrix/app/
```

Этот режим нужен только для локальной разработки и не подтверждает реальный launch payload Битрикс24.

## Bitrix24 integration draft

На портале Битрикс24 приложение должно открывать backend URL:

```text
https://<app-domain>/bitrix/app/
```

При запуске Bitrix24 передает OAuth-контекст. Backend использует `AUTH_ID` для вызова REST API Bitrix24 и получения текущего пользователя.
# bitrix_review
