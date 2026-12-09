from rest_framework import serializers

from materials.models import Course, Lesson


# === СЕРИАЛИЗАТОР УРОКА ===
class LessonSerializer(serializers.ModelSerializer):
    """Сериализатор для преобразования данных урока в JSON и обратно."""

    class Meta:
        model = Lesson
        # передаём в API все поля модели урока
        fields = '__all__'
        # поля только для чтения: отдаём в ответе, но игнорируем при отправке данных
        read_only_fields = ('owner', 'contributors')


# === СЕРИАЛИЗАТОР КУРСА ===
class CourseSerializer(serializers.ModelSerializer):
    """Сериализатор учебного курса с количеством уроков и их полным списком."""

    # вычисляемое поле для подсчёта количества уроков в курсе
    lessons_count = serializers.SerializerMethodField()
    # вложенный сериализатор для вывода всех уроков курса (имя совпадает с related_name='lessons')
    lessons = LessonSerializer(many=True, read_only=True)

    class Meta:
        model = Course
        # передаём все поля модели, а также вычисляемые и вложенные поля выше
        fields = '__all__'
        # поля только для чтения: отдаём в ответе, но игнорируем при отправке данных
        read_only_fields = ('owner', 'coauthors', 'updated_at')

    def get_lessons_count(self, instance):
        """Возвращает количество уроков, привязанных к курсу."""
        return instance.lessons.count()
