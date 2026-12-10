from django.conf import settings
from django.db import models


# === МОДЕЛЬ КУРСА ===
class Course(models.Model):
    """Модель учебного курса с поддержкой соавторства."""

    title = models.CharField(max_length=255, verbose_name='Название')
    # указываем в какую папку сохраняется картинка-превью
    preview = models.ImageField(upload_to='materials/courses/', blank=True, null=True, verbose_name='Превью')
    description = models.TextField(blank=True, null=True, verbose_name='Описание')
    # главный модератор / владелец курса
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,  # при удалении пользователя сохраняем курс
        blank=True,
        null=True,
        related_name='owned_courses',
        verbose_name='Главный автор (владелец)',
    )
    # команда соавторов курса
    coauthors = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='coauthored_courses',
        verbose_name='Соавторы курса',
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
    # ссылки на видео (URLField проверяет формат ссылки)
    video_url = models.URLField(blank=True, null=True, verbose_name='Ссылка на видео')
    # связываем уроки с курсом
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,  # курс удаляется со всеми уроками
        related_name='lessons',  # позволяет с курса достать уроки
        verbose_name='Курс',
    )
    # основной автор урока
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,  # при удалении пользователя уроки сохраняются
        blank=True,
        null=True,
        related_name='owned_lessons',
        verbose_name='Автор урока',
    )
    # соавторы урока (добавляются по осознанному выбору при редактировании)
    contributors = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='contributed_lessons',
        verbose_name='Соавторы урока',
    )

    # человекочитаемые названия модели в админке
    class Meta:
        verbose_name = 'Урок'
        verbose_name_plural = 'Уроки'

    # отображение названия урока
    def __str__(self):
        return self.title


# === МОДЕЛЬ ПОДПИСКИ НА КУРС ===
class Subscription(models.Model):
    """Модель подписки пользователя на обновления учебного курса."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='subscriptions',
        verbose_name='Пользователь',
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='subscriptions',
        verbose_name='Курс',
    )

    class Meta:
        verbose_name = 'Подписка'
        verbose_name_plural = 'Подписки'
        constraints = [
            models.UniqueConstraint(fields=('user', 'course'), name='unique_user_course_subscription')
        ]

    def __str__(self):
        return f'{self.user} подписан на {self.course}'
