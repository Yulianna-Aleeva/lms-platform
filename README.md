# Проект "LuMeNeXuS"

LMS-платформа для онлайн-обучения и размещения курсов.

**L·M·S** — *Lumen Mentis Seminarium* — «Там, где разум находит свет»  
**N·X** — *Novum Xenium* — «Дар каждому гостю»

## Быстрый запуск

1. Клонируйте репозиторий: `git clone https://github.com/Yulianna-Aleeva/lms-platform.git`
2. Установите зависимости: `poetry install && poetry shell`
3. Настройте файл окружения `.env` на основе [.env.example](.env.example).
4. Выполните миграции и создайте суперпользователя: `python manage.py migrate` и `python manage.py createsuperuser`.
5. Запустите сервер: `python manage.py runserver`.

## Эндпоинты API

Базовый адрес: `http://127.0.0.1:8000`

| Метод                           | Путь                         | Описание                                             |
|:--------------------------------|:-----------------------------|:-----------------------------------------------------|
| `GET`                           | `/admin/`                    | Административная панель Django                       |
| `GET`                           | `/api/`                      | Корень API (`Api Root`)                              |
| `GET`                           | `/api/docs/`                 | Интерактивная документация Swagger UI                |
| `GET`                           | `/api/redoc/`                | Документация API в формате ReDoc                     |
| `GET`                           | `/api/schema/`               | Схема OpenAPI (YAML/JSON)                            |
| `GET`, `POST`                   | `/api/courses/`              | Список курсов (с уроками) и создание курса           |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/api/courses/<id>/`         | Детальная карточка, обновление и удаление курса      |
| `GET`, `POST`                   | `/api/lessons/`              | Список всех уроков и создание нового урока           |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/api/lessons/<id>/`         | Детальная карточка, обновление и удаление урока      |
| `GET`, `PUT`, `PATCH`           | `/api/users/<id>/`           | Просмотр и редактирование профиля пользователя       |
| `GET`                           | `/api/payments/`             | Список платежей с фильтрацией и сортировкой          |
| `POST`                          | `/api/subscriptions/`        | Установка или снятие подписки на обновления курса    |
| `POST`                          | `/api/payments/create/`      | Создание платежа и получение ссылки на оплату Stripe |
| `GET`                           | `/api/payments/<id>/status/` | Проверка статуса оплаты сессии в Stripe              |

## Лицензия

Этот проект лицензирован по [лицензии MIT](LICENSE.txt).
