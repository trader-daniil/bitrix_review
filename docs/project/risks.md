# Project risks

Дата обновления: 2026-04-30

| ID | Риск | Вероятность | Влияние | Как снижаем | Статус |
|---|---|---:|---:|---|---|
| R-001 | Реальный launch payload коробочного Битрикс24 может отличаться от ожидаемого | medium | high | Проверить на тестовом портале и адаптировать `portal/services/bitrix.py` | open |
| R-002 | Неправильные frame/cookie/security headers могут сломать встраивание в Битрикс24 | medium | high | Отдельно проверить HTTPS, cookies, CSP/frame-ancestors на стенде | open |
| R-003 | Хранение refresh tokens без решения по шифрованию и ротации создаст риск безопасности | medium | high | Не хранить долгоживущие токены в MVP; перед chatbot сделать отдельное решение | open |
| R-004 | Chatbot добавит event handlers и фоновые REST-вызовы | high | medium | Держать backend единым и заранее не смешивать chatbot с MVP | open |
