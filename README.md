# Журнал инцидентов

[Демо](https://test.front.startunity.tw1.su/) · [Swagger UI](https://test.api.startunity.tw1.su/api/docs/) · [ReDoc](https://test.api.startunity.tw1.su/api/redoc/) · [OpenAPI JSON](https://test.api.startunity.tw1.su/api/schema/)

Django REST Framework, SQLite, Nuxt 3 и Vue 3.

## Запуск проекта

Нужны Docker и Docker Compose с поддержкой `--wait`. Выполните команды из корня проекта.

```sh
docker compose up -d --build --wait
```

Откройте [локальный журнал](http://127.0.0.1:18901/). При запуске Django применяет миграции и добавляет три примера. Команда `docker compose down` сохраняет данные SQLite в томе Docker.

В [локальном Swagger UI](http://127.0.0.1:18900/api/docs/) нажмите **Authorize**, введите `uk` или `m01` и подтвердите выбор. В методе GET нажмите **Try it out** → **Execute**. Для PATCH укажите ID и передайте значение из `next_status` в поле `status`. На демосервере изменения видны всем.

## Запуск тестов

В наборе 21 тест. Выполняйте команды из корня проекта. Django создаёт временную базу для тестов. При успешном завершении выводится `OK`.

**В запущенном Docker Compose**

```sh
docker compose exec -T api python manage.py test -v 2
```

**Без Docker** (uv и Python 3.12)

```sh
uv run --locked python backend/manage.py test -v 2
```

**Две ключевые проверки в Docker** — менеджер M01 не может изменить чужой инцидент (404), а переход `open → resolved` отклоняется без записи в базу (400).

```sh
docker compose exec -T api python manage.py test -v 2 \
  incidents.tests.test_api.IncidentAPITests.test_manager_cannot_modify_another_outlet \
  incidents.tests.test_api.IncidentAPITests.test_skip_is_rejected_without_writing
```

## Демонстрация

1. Руководитель УК видит все 3 записи. Выберите S1 и «Решён» — список пуст. Сбросьте фильтры.
2. Переключитесь на менеджера M01. Видны только I-001 и I-003.
3. Запустите команду curl. Для чужого I-002 сервер вернёт 404, за пропуск этапа у I-001 — 400. Оба статуса останутся без изменений.

   ```sh
   curl -i -X PATCH -H 'X-Demo-User: m01' -H 'Content-Type: application/json' \
     -d '{"status":"resolved"}' 'http://127.0.0.1:18900/api/incidents/{I-002,I-001}/'
   ```

4. У I-001 нажмите «Взять в работу», затем «Завершить». Выполните `docker compose restart api`, дождитесь запуска API и обновите страницу. Статус останется «Решён».

Для сброса примеров выполните `docker compose exec -T api python manage.py seed_incidents --reset`.

## Решения и ограничения

- Сервер ограничивает доступ по точке и разрешает только `open → in_progress → resolved`. Условный SQL UPDATE защищает от перезаписи изменившегося статуса.
- Любой посетитель может выбрать роль через `X-Demo-User` (`uk` или `m01`). Данные общие и синтетические. Интерфейс фильтрует записи в браузере. Интеграции с iiko нет.

## Если сайт работает, но заказы не поступают в iiko

1. Сверить принятые, оплаченные и подтверждённые в iiko заказы по времени, точкам и каналам. Уведомить поддержку и затронутые точки.
2. Сохранить заказы и статусы оплаты в надёжной очереди. Если это невозможно, приостановить приём заказов и оплату на затронутых точках.
3. Проследить заказ по ID от БД через очередь до ответа iiko. Проверить ошибки, доступность, авторизацию и последние изменения.
4. Устранить причину или откатить изменение. Проверить контрольный заказ и постепенно возобновить приём.
5. Сверить данные с iiko и ручной выдачей. Дослать только недостающие заказы с прежними ID без повторного списания. Проверить очередь и дубли.

## Время и ИИ

Реализация проекта с помощью Codex заняла 1,5 часа. ИИ помог написать API, интерфейс и тесты, настроить Docker и Nginx. Проверки включали тесты Django, Ruff, типизацию и сборку Nuxt, сценарии Playwright в Chromium.
