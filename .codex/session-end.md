# Codex session end

В конце сессии Codex должен:

1. Проверить Git:
   ```bash
   git status --short
   git status -sb
   git diff --stat
   ```
2. Обновить документацию:
   - `docs/project/status.md`
   - `docs/plans/current-plan.md`
   - `docs/dev-log/YYYY-MM-DD.md`
   - ADR, если было решение.
3. Выполнить context compaction, если сессия была длинной или содержала важные решения.
4. Проверить, нет ли временных файлов и секретов.
5. Предложить атомарные коммиты.
6. Убедиться, что локальное состояние понятно.
7. Напомнить о push.
8. Если что-то остается локально, записать причину в dev-log.
