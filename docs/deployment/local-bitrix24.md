# Local Bitrix24 stand

Дата обновления: 2026-05-04

## Цель

Нужен отдельный тестовый Битрикс24, чтобы проверить реальный launch payload локального приложения и REST/OAuth-сценарий.

Боевой портал для первых проверок не используем.

## Предпочтительная схема

```text
Staff LK: Docker Compose на хосте
Bitrix24: отдельная VM/стенд
```

Приложение уже доступно на хосте:

```text
http://127.0.0.1:8000/bitrix/app/
```

Для VM Bitrix24 `127.0.0.1` будет означать саму VM, поэтому Bitrix24 должен видеть приложение по адресу хоста или через проброс портов.

## Текущий локальный факт

Актуальная VM:

```text
Name: Bitrix24-Local
HTTP port forward: 127.0.0.1:8080 -> VM:80
Browser URL: http://b24.local:8080/
App page: http://b24.local:8080/marketplace/app/1/
SSH forward: 127.0.0.1:2222 -> VM:22
```

В VM установлен тестовый коробочный Битрикс24.

Важно: портал в VM настроен как name-based virtual host `b24.local`. Если открыть
`http://127.0.0.1:8080/`, браузер попадет в default Apache/nginx vhost и получит
`403 Forbidden`. Для браузерной проверки на хосте должна быть запись:

```text
127.0.0.1 b24.local
```

Если в системе включен proxy, `b24.local` должен быть добавлен в список исключений
proxy. Иначе Chrome может отдавать `HTTP ERROR 502`, хотя прямой запрос к VM
получает `200 OK`.

Локальное приложение в Битрикс24:

```text
Name: Личный кабинет
Client ID: local.staff.lk
Handler URL: http://b24.local:8000/bitrix/app/
Scope: basic,user,placement
```

Пункт в левом меню:

```text
User: employee.test
Bitrix user ID: 2
Menu option: intranet / left_menu_standard_items_s1
Menu item ID: 1650861926
Menu item link: /marketplace/app/1/
Menu item text: Личный кабинет
```

Это пользовательское закрепление пункта меню для тестового сотрудника. Для
production нужно отдельно решить, будет ли пункт добавляться глобально для всех
сотрудников, через настройку меню Битрикс24, или пользователь сможет закреплять
его сам.

Почему не `http://127.0.0.1:8000/bitrix/app/`: при открытии приложения внутри
портала iframe становится cross-site относительно `b24.local`, браузер не сохраняет
Django session cookie, и появляется redirect loop между `/settings/` и `/bitrix/app/`.
Для локальной проверки портал и приложение должны идти через один hostname
`b24.local`, но на разных портах.

Тестовые пользователи созданы в VM и переданы разработчику в текущей сессии. Пароли не фиксируем в репозитории.

## Локальная особенность demo-VM

При запуске локального приложения штатный Bitrix app-layout сначала вернул:

```text
verification_needed: License check failed
```

Для локальной проверки принципа в VM добавлен временный обработчик:

```text
/home/bitrix/www2/bitrix/php_interface/init.php
```

Он подменяет REST auth provider только для `local.staff.lk` и выдает локальный тестовый токен. Это workaround только для demo-VM. На боевом портале так делать нельзя: там должен использоваться штатный OAuth/local app механизм Битрикс24.

## Что нужно сделать

1. Проверить запуск приложения вручную в браузере через пункт `Личный кабинет` в левом меню.
2. Создать Django superuser/staff пользователя.
3. Проверить `/app-admin/settings/`.
4. Для следующего стенда заменить HTTP/localhost схему на HTTPS URL.

## Staff LK URL

Наше приложение запускается отдельно в Docker Compose.

Локальные URL:

```text
http://127.0.0.1:8000/bitrix/app/
http://b24.local:8000/bitrix/app/
http://10.1.140.4:8000/bitrix/app/
```

Для REST-вызова из контейнера к локальной VM используется:

```text
BITRIX_REST_DOMAIN_OVERRIDES=b24.local=host.docker.internal:8080
```

При этом Django сохраняет исходный `Host: b24.local`, чтобы запрос попал в правильный Bitrix virtual host.
