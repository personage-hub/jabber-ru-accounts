# jabber-ru-accounts

Сервис аккаунтов jabber.ru: регистрация, вход, восстановление пароля, личный кабинет.

## Стек
- **Бэкенд:** шаблон [modern-python/litestar-sqlalchemy-template](https://github.com/modern-python/litestar-sqlalchemy-template): Python 3.14, Litestar, modern-di, lite-bootstrap, SQLAlchemy 2 + advanced-alchemy, Alembic, PostgreSQL, granian.
- **Фронтенд:** React + TypeScript, Vite, React Router.
- **XMPP:** HTTP API ejabberd от имени служебного аккаунта.

## Структура
```
backend/
  app/
    application.py   сборка приложения (lite-bootstrap)
    ioc.py           DI-контейнер modern-di
    settings.py      настройки из переменных окружения
    exceptions.py    ответы на ошибки
    api/             эндпоинты
    resources/       движок БД, HTTP-клиент
    services/        капча, ejabberd, почта
  migrations/
  tests/
frontend/
deploy/              пример конфига nginx
docs/                требования
```

## Бэкенд
```bash
cd backend
just install
just test
just run
just migration -m "описание"
```
Все переменные окружения перечислены в `backend/.env.example`.

## Фронтенд
```bash
cd frontend
npm install
npm run dev
npm run typecheck && npm test
```
В режиме разработки `/api` проксируется на `http://localhost:8000`.

## Капча
Провайдер задаётся `CAPTCHA_PROVIDER`: `dummy`, `hcaptcha` или `turnstile`.
