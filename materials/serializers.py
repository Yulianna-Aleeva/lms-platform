from rest_framework import serializers

from materials.models import Course, Lesson


# === СЕРИАЛИЗАТОР КУРСА ===
class CourseSerializer(serializers.ModelSerializer):
    """Сериализатор для преобразования данных учебного курса в JSON и обратно."""

    class Meta:
        model = Course
        # передаём в API все поля модели курса
        fields = '__all__'
        # поля только для чтения: отдаём в ответе, но игнорируем при отправке данных
        read_only_fields = ('owner', 'coauthors', 'updated_at')


# === СЕРИАЛИЗАТОР УРОКА ===
class LessonSerializer(serializers.ModelSerializer):
    """Сериализатор для преобразования данных урока в JSON и обратно."""

    class Meta:
        model = Lesson
        # передаём в API все поля модели урока
        fields = '__all__'
        # поля только для чтения: отдаём в ответе, но игнорируем при отправке данных
        read_only_fields = ('owner', 'contributors')
