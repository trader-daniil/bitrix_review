# Codex session start

В начале сессии Codex должен:

1. Определить текущего разработчика.
2. Прочитать `AGENTS.md`.
3. Прочитать:
   - `docs/process/project-philosophy.md`
   - `docs/process/decision-engine.md`
   - `docs/process/stop-factors.md`
   - `docs/process/context-gathering.md`
   - `docs/process/instruction-priority.md`
   - `docs/plans/current-plan.md`
   - `docs/project/status.md`
4. Проверить Git:
   ```bash
   git status -sb
   git fetch --all --prune
   git status -sb
   ```
5. Проверить последние dev-log записи.
6. Выявить стоп-факторы.
7. Сформулировать безопасный следующий шаг.

Если задача простая и локальная, не перегружать старт лишним исследованием.
Если задача системная, расширить сбор контекста.
