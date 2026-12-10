# Проект "LuMeNeXuS"

LMS-платформа для онлайн-обучения и размещения курсов.

**L·M·S** — *Lumen Mentis Seminarium* — «Там, где разум находит свет»  
**N·X** — *Novum Xenium* — «Дар каждому гостю»

## Технологический стек

* **Backend:** Python 3.10+, Django 5.x, Django REST Framework
* **База данных:** PostgreSQL
* **Авторизация и безопасность:** JWT (`djangorestframework-simplejwt`), CORS (`django-cors-headers`), разграничение
  прав доступа (владельцы, соавторы, модераторы)
* **Интеграции и инструменты:** Stripe API (`stripe`), фильтрация (`django-filter`), документация OpenAPI (
  `drf-spectacular`), тестирование (`coverage`)

## Быстрый запуск

1. Клонируйте репозиторий: `git clone https://github.com/Yulianna-Aleeva/lms-platform.git`
2. Установите зависимости: `poetry install` и активируйте окружение `poetry env activate` (или через
   `pip install -r requirements.txt`).
3. Создайте файл `.env` в корне проекта по шаблону [.env.example](.env.example) (список переменных см. в разделе ниже).
4. Выполните миграции и загрузите базовые фикстуры (при необходимости):
   ```sh
   python manage.py migrate
   python manage.py loaddata users/fixtures/groups.json
   python manage.py loaddata fixtures/payments.json
   ```
5. Создайте суперпользователя: `python manage.py createsuperuser`
6. Запустите сервер: `python manage.py runserver`.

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
| `GET`, `PUT`, `PATCH`, `DELETE` | `/api/users/<id>/`                      | Просмотр, редактирование и удаление профиля                     |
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

Запуск тестов с замером покрытия кода (`coverage`):

```sh
coverage run --source='.' --omit='*/migrations/*,manage.py,config/*' manage.py test
coverage report -m
```

## Лицензия

Этот проект лицензирован по [лицензии MIT](LICENSE.txt).
