from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


# === МЕНЕДЖЕР ПОЛЬЗОВАТЕЛЕЙ ===
class UserManager(BaseUserManager):
    """Менеджер для создания пользователей с авторизацией по email."""

    # запоминаем менеджер в миграциях, чтобы он работал и на чистой БД
    use_in_migrations = True

    # внутренний шаблон создания пользователя (напрямую не вызывать)
    def _create_user(self, email, password, **extra_fields):
        # проверяем на пустой email
        if not email:
            raise ValueError('Поле email должно быть заполнено')
        # приводим доменную часть к нижнему регистру
        email = self.normalize_email(email)
        # создаём объекты пользователя с дополнительными полями
        user = self.model(email=email, **extra_fields)
        # хэшируем пароль для безопасности, чтобы в базе лежал хэш, а не открытый пароль
        user.set_password(password)
        # сохраняем в ту БД, из которой вызвали менеджер
        user.save(using=self._db)
        # возвращаем пользователя
        return user

    # создание обычного пользователя
    def create_user(self, email, password=None, **extra_fields):
        # setdefault подставляет значение, только если оно НЕ передано снаружи
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        return self._create_user(email, password, **extra_fields)

    # создание суперпользователя
    def create_superuser(self, email, password, **extra_fields):
        # у суперпользователя есть доступ в админку (is_staff) и все права (is_superuser)
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self._create_user(email, password, **extra_fields)


# === МОДЕЛЬ ПОЛЬЗОВАТЕЛЯ ===
class User(AbstractUser):
    """Кастомная модель пользователя с переопределением авторизации по email."""

    # удаляем стандартное поле username
    username = None
    # делаем email обязательным и уникальным для избежания создания двух аккаунтов на одну почту
    email = models.EmailField(unique=True, verbose_name='Почта')
    # дополнительные поля профиля по заданию необязательные к заполнению
    phone = models.CharField(max_length=35, blank=True, null=True, verbose_name='Телефон')
    city = models.CharField(max_length=100, blank=True, null=True, verbose_name='Город')
    # и указываем в какую папку сохраняется аватар (для ImageField нужна библиотека Pillow!)
    avatar = models.ImageField(upload_to='users/avatars/', blank=True, null=True, verbose_name='Аватар')

    # используем наш менеджер
    objects = UserManager()

    # указываем поле для входа — email (для createsuperuser и аутентификации)
    USERNAME_FIELD = 'email'
    # дополнительные обязательные поля при создании суперпользователя
    REQUIRED_FIELDS = []

    # указываем человекочитаемые названия модели в админке
    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    # как отображаем объект: почта Пользователя
    def __str__(self):
        return self.email
