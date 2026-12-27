# Проект "LuMeNeXuS"

LMS-платформа для онлайн-обучения и размещения курсов.

**L·M·S** — *Lumen Mentis Seminarium* — «Там, где разум находит свет»  
**N·X** — *Novum Xenium* — «Дар каждому гостю»

## Технологический стек

* **Backend:** Python 3.10+, Django 5.x, Django REST Framework
* **База данных:** PostgreSQL
* **Авторизация и безопасность:** JWT (`djangorestframework-simplejwt`), CORS (`django-cors-headers`),
  разграничение прав доступа (владельцы, соавторы, модераторы)
* **Интеграции и инструменты:** Stripe API (`stripe`), фоновые и периодические задачи (`Celery`, `Redis`,
  `django-celery-beat`), фильтрация (`django-filter`), документация OpenAPI (`drf-spectacular`), тестирование
  (`coverage`)
* **Контейнеризация и CI/CD:** Docker, Docker Compose, Nginx, GitHub Actions

## Запуск через Docker

1. Клонируйте репозиторий: `git clone https://github.com/Yulianna-Aleeva/lms-platform.git`
2. Создайте файл `.env` в корне проекта по шаблону [.env.example](.env.example).
3. Соберите образы и запустите все сервисы в фоновом режиме:
   ```sh
   docker compose up -d --build
   ```
4. При необходимости загрузите базовые фикстуры и создайте суперпользователя:
   ```sh
   docker compose exec web python manage.py loaddata users/fixtures/groups.json
   docker compose exec web python manage.py loaddata users/fixtures/payments.json
   docker compose exec web python manage.py createsuperuser
   ```
5. Проект будет доступен по адресу `http://127.0.0.1:8000` (Swagger UI — `http://127.0.0.1:8000/api/docs/`).
6. Для остановки контейнеров выполните `docker compose down`.

## Быстрый запуск

1. Клонируйте репозиторий: `git clone https://github.com/Yulianna-Aleeva/lms-platform.git`
2. Установите зависимости: `poetry install` и активируйте окружение `poetry env activate` (или через
   `pip install -r requirements.txt`).
3. Создайте файл `.env` в корне проекта по шаблону [.env.example](.env.example) (список переменных см. в разделе ниже).
4. Выполните миграции и загрузите базовые фикстуры (при необходимости):
   ```sh
   python manage.py migrate
   python manage.py loaddata users/fixtures/groups.json
   python manage.py loaddata users/fixtures/payments.json
   ```
5. Создайте суперпользователя: `python manage.py createsuperuser`
6. Запустите сервер: `python manage.py runserver`.

## Переменные окружения (.env)

* `SECRET_KEY`, `DEBUG` — секретный ключ и режим отладки Django.
* `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` — параметры подключения к PostgreSQL.
* `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` — параметры инициализации контейнера PostgreSQL
  (должны совпадать с `DB_NAME`, `DB_USER`, `DB_PASSWORD`).
* `STRIPE_API_KEY` — секретный ключ платёжной системы Stripe.
* `REDIS_LOCATION` — адрес Redis для брокера сообщений и результатов Celery.
* `CORS_ALLOWED_ORIGIN` — разрешённый источник фронтенда для CORS и редиректа после оплаты.
* `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_SSL`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` — параметры SMTP-сервера для
  отправки писем.

## Запуск фоновых и периодических задач (Celery)

При запущенном брокере Redis выполните в отдельных терминалах:

`celery -A config worker -l INFO`

`celery -A config beat -l INFO`

*(Для запуска воркера на Windows используйте пул `solo`: `celery -A config worker -l INFO --pool=solo`).*

## Эндпоинты API

Базовый адрес локального сервера: `http://127.0.0.1:8000`

| Метод                           | Путь                                    | Описание                                                        |
|:--------------------------------|:----------------------------------------|:----------------------------------------------------------------|
| `GET`                           | `/admin/`                               | Административная панель Django                                  |
| `GET`                           | `/api/`                                 | Корень API (`Api Root`)                                         |
| `GET`                           | `/api/docs/`                            | Интерактивная документация Swagger UI                           |
| `GET`                           | `/api/redoc/`                           | Документация API в формате ReDoc                                |
| `GET`                           | `/api/schema/`                          | Схема OpenAPI (YAML/JSON)                                       |
| `POST`                          | `/api/users/register/`                  | Регистрация нового пользователя                                 |
| `POST`                          | `/api/users/token/`                     | Получение пары JWT-токенов (`access` и `refresh`)               |
| `POST`                          | `/api/users/token/refresh/`             | Обновление `access`-токена по `refresh`-токену                  |
| `GET`                           | `/api/users/`                           | Список пользователей (публичная информация)                     |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/api/users/<id>/`                      | Просмотр профиля; редактирование и удаление своего профиля      |
| `GET`, `POST`                   | `/api/courses/`                         | Список курсов (с уроками и признаком подписки) и создание курса |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/api/courses/<id>/`                    | Детальная карточка, обновление и удаление курса                 |
| `POST`                          | `/api/courses/<id>/add_coauthor/`       | Добавление соавтора курса                                       |
| `POST`                          | `/api/courses/<id>/remove_coauthor/`    | Удаление соавтора курса                                         |
| `POST`                          | `/api/courses/<id>/transfer_ownership/` | Передача прав главного автора курса соавтору                    |
| `GET`, `POST`                   | `/api/lessons/`                         | Список доступных уроков и создание нового урока                 |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/api/lessons/<id>/`                    | Детальная карточка, обновление и удаление урока                 |
| `POST`                          | `/api/subscriptions/`                   | Установка или снятие подписки на обновления курса               |
| `GET`                           | `/api/payments/`                        | Список платежей с фильтрацией и сортировкой                     |
| `POST`                          | `/api/payments/create/`                 | Создание платежа и получение ссылки на оплату Stripe            |
| `GET`                           | `/api/payments/<id>/status/`            | Проверка статуса оплаты сессии в Stripe                         |

## Тестирование и покрытие

Обычный запуск тестов:

```sh
python manage.py test
```

Запуск тестов с замером покрытия кода (`coverage`):

```sh
coverage run --source='.' --omit='*/migrations/*,manage.py,config/*' manage.py test
coverage report -m
```

## Деплой на сервер и CI/CD

Проект развёрнут на облачном сервере Ubuntu через Docker Compose и Nginx с автоматическим пайплайном GitHub Actions.

- **Сервер:** http://153.51.190.203/api/docs/
- **Архитектура:**
    - Nginx принимает трафик на порту 80, отдаёт статику и медиа, остальные запросы проксирует в контейнер Django.
    - Файрвол ufw открывает только порты 22, 80 и 443; контейнеры перезапускаются автоматически.
- **Автоматизация CI/CD:**
    - При каждом `push` и `pull_request` поднимаются сервисы PostgreSQL и Redis и запускаются тесты.
    - После успешного прохождения тестов пайплайн подключается к серверу по SSH и перезапускает контейнеры.

## Лицензия

Этот проект лицензирован по [лицензии MIT](LICENSE.txt).
