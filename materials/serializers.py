from rest_framework import serializers

from materials.models import Course, Lesson, Subscription
from materials.validators import VideoUrlValidator


# === СЕРИАЛИЗАТОР УРОКА ===
class LessonSerializer(serializers.ModelSerializer):
    """Сериализатор урока с валидацией видеоссылок и отметкой соавторства."""

    is_coauthor = serializers.BooleanField(default=False, write_only=True, required=False)

    class Meta:
        model = Lesson
        # передаём в API все поля модели урока
        fields = '__all__'
        # поля только для чтения: отдаём в ответе, но игнорируем при отправке данных
        read_only_fields = ('owner', 'contributors')
        # проверяем ссылки во всех текстовых полях и поле видеоссылки урока
        validators = [
            VideoUrlValidator(field='video_url'),
            # VideoUrlValidator(field='title'),
            # VideoUrlValidator(field='description'),
        ]

    def create(self, validated_data):
        """Удаляет служебный флаг is_coauthor перед созданием экземпляра урока в БД."""
        validated_data.pop('is_coauthor', False)
        return super().create(validated_data)

    def update(self, instance, validated_data):
        """Обновляет урок и фиксирует текущего редактора в соавторах только при включённой галочке."""
        is_coauthor = validated_data.pop('is_coauthor', False)
        lesson = super().update(instance, validated_data)

        request = self.context.get('request')
        user = getattr(request, 'user', None)

        if user and user.is_authenticated and lesson.owner != user:
            if is_coauthor:
                lesson.contributors.add(user)
            else:
                lesson.contributors.remove(user)

        return lesson


# === СЕРИАЛИЗАТОР КУРСА ===
class CourseSerializer(serializers.ModelSerializer):
    """Сериализатор учебного курса с количеством уроков, их списком и признаком подписки."""

    # вычисляемое поле для подсчёта количества уроков в курсе
    lessons_count = serializers.SerializerMethodField()
    # вложенный сериализатор для вывода всех уроков курса (имя совпадает с related_name='lessons')
    lessons = LessonSerializer(many=True, read_only=True)
    is_subscribed = serializers.SerializerMethodField()

    class Meta:
        model = Course
        # передаём все поля модели, а также вычисляемые и вложенные поля выше
        fields = '__all__'
        # поля только для чтения: отдаём в ответе, но игнорируем при отправке данных
        read_only_fields = ('owner', 'coauthors', 'updated_at')
        # запрещаем сторонние ссылки в названии и описании курса
        # validators = [
        #     VideoUrlValidator(field='title'),
        #     VideoUrlValidator(field='description'),
        # ]

    def get_lessons_count(self, instance) -> int:
        """Возвращает количество уроков, привязанных к курсу."""
        return instance.lessons.count()

    def get_is_subscribed(self, instance) -> bool:
        """Возвращает True, если текущий пользователь подписан на обновления курса."""
        request = self.context.get('request')
        user = getattr(request, 'user', None)
        if user and user.is_authenticated:
            return Subscription.objects.filter(user=user, course=instance).exists()
        return False
