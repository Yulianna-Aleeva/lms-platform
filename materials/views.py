"""
API-представления (контроллеры) для курсов и уроков.
- viewsets объединяет операции над ресурсом.
  ModelViewSet предоставляет полный набор CRUD-операций.
- generics содержит базовые классы для типовых API-операций:
  ListCreateAPIView — получение списка и создание объектов,
  RetrieveUpdateDestroyAPIView — просмотр, изменение и удаление объекта.
- queryset задаёт набор доступных объектов.
  Методы select_related и prefetch_related сокращают количество запросов
  при обращении к связанным объектам.
- serializer_class задаёт сериализатор для преобразования объектов
  в данные JSON и обратно.
"""

from rest_framework import generics, viewsets

from materials.models import Course, Lesson
from materials.serializers import CourseSerializer, LessonSerializer


# === КУРСЫ (VIEWSET) ===
class CourseViewSet(viewsets.ModelViewSet):
    """Полный CRUD для курсов: список (GET), создание (POST),
    просмотр (GET), обновление (PUT/PATCH), удаление (DELETE)."""

    queryset = Course.objects.select_related('owner').prefetch_related('coauthors', 'lessons')
    serializer_class = CourseSerializer


# === УРОКИ: СПИСОК И СОЗДАНИЕ (GENERIC) ===
class LessonListCreateAPIView(generics.ListCreateAPIView):
    """Контроллер для получения списка уроков (GET) и создания нового урока (POST)."""

    queryset = Lesson.objects.select_related('course', 'owner').prefetch_related('contributors')
    serializer_class = LessonSerializer


# === УРОКИ: ОДИН ОБЪЕКТ (GENERIC) ===
class LessonRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    """Контроллер для просмотра (GET), изменения (PUT/PATCH) и удаления (DELETE) одного урока."""

    queryset = Lesson.objects.select_related('course', 'owner').prefetch_related('contributors')
    serializer_class = LessonSerializer
