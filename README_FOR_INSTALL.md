# Как установить эту систему документации

1. Распакуйте архив в корень репозитория.
2. Убедитесь, что `AGENTS.md` лежит в корне проекта.
3. Создайте профиль разработчика:

```bash
mkdir -p docs/developers/daniil
cp docs/developers/_template/profile.md docs/developers/daniil/profile.md
cp docs/developers/_template/working-notes.md docs/developers/daniil/working-notes.md
```

4. Заполните базовые документы:

- `docs/project/vision.md`
- `docs/project/status.md`
- `docs/architecture/overview.md`
- `docs/plans/current-plan.md`

5. При необходимости перенесите правила из `.gitignore.docs.example` в `.gitignore`.

6. Сделайте первый коммит:

```bash
git add AGENTS.md docs .codex README_FOR_INSTALL.md .gitignore.docs.example
git commit -m "docs(project): add codex project operating system"
```

## Что делать дальше

В начале каждой рабочей сессии просите Codex:

- прочитать `AGENTS.md`;
- проверить `.codex/session-start.md`;
- проверить Git;
- свериться с текущим планом;
- работать через Decision Engine.

В конце сессии просите Codex:

- пройти `.codex/session-end.md`;
- обновить dev-log;
- проверить Git;
- подготовить коммиты.

## Что изменилось в v4

Добавлены правила, согласованные с современными рекомендациями OpenAI для агентной разработки:

- `docs/process/context-gathering.md` — сколько контекста собирать перед действием;
- `docs/process/tool-usage.md` — как использовать shell, patch-подход и проверки;
- `docs/process/instruction-priority.md` — как разрешать конфликты правил;
- `docs/process/context-compaction.md` — как сохранять длинный контекст;
- `docs/process/response-style.md` — как управлять подробностью без шаблонов.

`AGENTS.md` обновлен так, чтобы Codex видел эти правила сразу.
