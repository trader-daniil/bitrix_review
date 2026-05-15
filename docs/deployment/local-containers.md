# Local containers

Дата обновления: 2026-04-30

## Назначение

Локальная разработка приложения должна идти в контейнерах, чтобы среда была ближе к будущему серверному развертыванию.

## Состав

| Service | Назначение | Доступ с хоста |
|---|---|---|
| `web` | Django-приложение | `http://127.0.0.1:8000` |
| `db` | PostgreSQL для приложения | не публикуется наружу |

PostgreSQL доступен приложению внутри Docker-сети по имени `db`.

## Запуск

```bash
docker compose up --build
```

В локальном compose включен `ALLOW_DEV_LOGIN=true`, поэтому приложение можно открыть без Битрикс24:

```text
http://127.0.0.1:8000/bitrix/app/
```

## Проверки

```bash
docker compose exec -T web python manage.py check
docker compose exec -T web python manage.py makemigrations --check --dry-run
docker compose exec -T web python manage.py test
```

## Администратор приложения

```bash
docker compose exec web python manage.py createsuperuser
```

Администратор приложения определяется Django-флагами `is_staff` / `is_superuser`, а не правами администратора Битрикс24.

## Что не попадает в Git

- Docker volumes.
- Локальная БД.
- `.env`.
- VirtualBox/Bitrix24 файлы.
- `bitrix24-local/`, если временно используется внутри корня проекта.

