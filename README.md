# jabber-ru-accounts

Сервис аккаунтов jabber.ru: регистрация, вход, восстановление пароля, личный кабинет.

## Стек
- **Бэкенд:** Python 3.12+, Litestar, SQLAlchemy (advanced-alchemy), Alembic, PostgreSQL, Redis.
- **Фронтенд:** React + TypeScript, Vite, React Router.
- **XMPP:** HTTP API ejabberd от имени служебного аккаунта.

## Структура
```
backend/
  src/jabber_accounts/
    app.py         сборка приложения
    config.py      настройки (переменные окружения JA_*)
    services.py    DI: капча, ejabberd, почта
    captcha/       капча с выбором провайдера (dummy, hcaptcha, turnstile)
    ejabberd/      клиент API ejabberd + фейк для тестов
    mail/          отправка писем (SMTP / в память)
    errors.py      понятные ошибки вместо голого 50x
    logging.py     HTTP-лог и лог действий
  migrations/      Alembic
  tests/
frontend/          React + TS
deploy/            пример конфига nginx
docs/              требования
```

## Запуск для разработки
```bash
docker compose up -d                     # PostgreSQL и Redis

cd backend
cp .env.example .env
uv sync
uv run alembic upgrade head
uv run litestar --app jabber_accounts.app:app run --reload --port 8000

cd ../frontend
npm install
npm run dev                              # http://localhost:5173, /api проксируется на :8000
```

## Проверки
```bash
cd backend && uv run ruff check . && uv run mypy && uv run pytest
cd frontend && npm run typecheck && npm test
```

## Капча
Провайдер задаётся `JA_CAPTCHA__PROVIDER`. Новый провайдер: класс с методом
`verify(token, remote_ip)` и строка в `_PROVIDERS` в `captcha/__init__.py`.
