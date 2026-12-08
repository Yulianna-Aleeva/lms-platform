# Проект "LuMeNeXuS"

LMS-платформа для онлайн-обучения и размещения курсов и полезных материалов.

**L·M·S** — *Lumen Mentis Seminarium* — «Там, где разум находит свет»  
**N·X** — *Novum Xenium* — «Дар каждому гостю»

## Стек

Python 3.10+, Django 5.x, Django REST Framework, PostgreSQL, Poetry.

## Установка и запуск

1. Клонируйте репозиторий:

```sh
git clone https://github.com/Yulianna-Aleeva/lms-platform.git
cd lms-platform
```

2. Установите зависимости:

```sh
poetry install
```

3. Скопируйте `.env.example` в `.env` и заполните параметры подключения к PostgreSQL (`lms_db`).

4. Примените миграции и запустите сервер:

```sh
python manage.py migrate
python manage.py runserver
```

## Эндпоинты API (Этап 1 — доступ открыт для тестирования)

- `GET /admin/` — административная панель Django
- `GET /api/` — корень API (`Api Root`)
- `CRUD /api/courses/` — курсы (`CourseViewSet`)
- `CRUD /api/lessons/` — уроки (`ListCreate` / `RetrieveUpdateDestroy`)
- `GET, PUT, PATCH /api/users/<id>/` — просмотр и редактирование профиля

## Лицензия

Этот проект лицензирован по [лицензии MIT](LICENSE.txt).
