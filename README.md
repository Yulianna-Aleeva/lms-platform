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

## Эндпоинты API

| Метод                           | Путь                 | Описание                                                    |
|:--------------------------------|:---------------------|:------------------------------------------------------------|
| `GET`                           | `/admin/`            | Административная панель Django                              |
| `GET`                           | `/api/`              | Корень API (`Api Root`)                                     |
| `GET`, `POST`                   | `/api/courses/`      | Список курсов (с уроками и их количеством) и создание курса |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/api/courses/<id>/` | Детальная карточка, обновление и удаление курса             |
| `GET`, `POST`                   | `/api/lessons/`      | Список всех уроков и создание нового урока                  |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/api/lessons/<id>/` | Детальная карточка, обновление и удаление урока             |
| `GET`, `PUT`, `PATCH`           | `/api/users/<id>/`   | Просмотр (с историей платежей) и редактирование профиля     |
| `GET`                           | `/api/payments/`     | Список платежей (фильтрация и сортировка по дате)           |

## Лицензия

Этот проект лицензирован по [лицензии MIT](LICENSE.txt).
