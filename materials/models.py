from django.conf import settings
from django.db import models


# === МОДЕЛЬ КУРСА ===
class Course(models.Model):
    """Модель учебного курса."""

    title = models.CharField(max_length=255, verbose_name='Название')
    # указываем в какую папку сохраняется картинка-превью
    preview = models.ImageField(upload_to='materials/courses/', blank=True, null=True, verbose_name='Превью')
    description = models.TextField(blank=True, null=True, verbose_name='Описание')
    # связь с пользователем-владельцем курса
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,  # при удалении пользователя сохраняем курс
        blank=True,
        null=True,
        verbose_name='Владелец',
    )
    # авто-обновление даты при каждом сохранении
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')

    # человекочитаемые названия модели в админке
    class Meta:
        verbose_name = 'Курс'
        verbose_name_plural = 'Курсы'

    # отображение названия курса
    def __str__(self):
        return self.title


# === МОДЕЛЬ УРОКА ===
class Lesson(models.Model):
    """Модель урока, привязанного к курсу."""

    title = models.CharField(max_length=255, verbose_name='Название')
    description = models.TextField(blank=True, null=True, verbose_name='Описание')
    # указываем в какую папку сохраняется картинка-превью
    preview = models.ImageField(upload_to='materials/lessons/', blank=True, null=True, verbose_name='Превью')
    # и ссылки на видео (URLField проверяет формат ссылки)
    video_url = models.URLField(blank=True, null=True, verbose_name='Ссылка на видео')
    # связываем уроки с курсом
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,  # при удалении курса - все его уроки тоже удаляются
        related_name='lessons',  # позволяет с курса достать уроки
        verbose_name='Курс',
    )
    # связь с пользователем-владельцем уроков
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,  # при удалении пользователя уроки сохраняются, обнуляем поле.
        blank=True,
        null=True,
        verbose_name='Владелец',
    )

    # человекочитаемые названия модели в админке
    class Meta:
        verbose_name = 'Урок'
        verbose_name_plural = 'Уроки'

    # отображение названия урока
    def __str__(self):
        return self.title
