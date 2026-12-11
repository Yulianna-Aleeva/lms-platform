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

from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from datetime import timedelta
from materials.models import Course, Lesson, Subscription
from materials.paginators import MaterialsPagination
from materials.permissions import (
    IsCourseOwner,
    IsCourseOwnerOrCoauthor,
    IsLessonOwnerOrCourseStaff,
    IsModer,
)
from materials.serializers import CourseSerializer, LessonSerializer
from materials.tasks import send_course_update_email
from users.models import User


# === КУРСЫ ===
class CourseViewSet(viewsets.ModelViewSet):
    """CRUD по курсам с разграничением прав (модератор, владелец, соавтор) и управлением командой."""

    serializer_class = CourseSerializer
    pagination_class = MaterialsPagination

    def get_queryset(self):
        """Модератор видит все курсы; пользователь — только свои и те, где он соавтор."""
        if getattr(self, 'swagger_fake_view', False):
            return Course.objects.none()
        base_qs = Course.objects.select_related('owner').prefetch_related('coauthors', 'lessons')
        user = self.request.user
        if not user.is_authenticated:
            return base_qs.none()
        if user.groups.filter(name='moderators').exists():
            return base_qs
        return base_qs.filter(Q(owner=user) | Q(coauthors=user)).distinct()

    def perform_create(self, serializer):
        """Привязываем создаваемый курс к текущему авторизованному пользователю."""
        serializer.save(owner=self.request.user)

    def perform_update(self, serializer):
        """После обновления курса запускает рассылку, если курс не обновлялся более 4 часов."""
        previous_updated_at = serializer.instance.updated_at
        course = serializer.save()

        if timezone.now() - previous_updated_at > timedelta(hours=4):
            send_course_update_email.delay(course.pk)

    def get_permissions(self):
        """Настраиваем права доступа отдельно для каждого действия (action)."""
        if self.action == 'create':
            permission_classes = [IsAuthenticated, ~IsModer]
        elif self.action == 'destroy':
            permission_classes = [IsAuthenticated, IsCourseOwner]
        elif self.action in ('update', 'partial_update', 'retrieve'):
            permission_classes = [IsAuthenticated, IsModer | IsCourseOwnerOrCoauthor]
        elif self.action in ('add_coauthor', 'remove_coauthor', 'transfer_ownership'):
            permission_classes = [IsAuthenticated, IsModer | IsCourseOwner]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]

    @action(detail=True, methods=['post'])
    def add_coauthor(self, request, pk=None):
        """Добавляет пользователя в соавторы курса по user_id."""
        course = self.get_object()
        user_id = request.data.get('user_id')
        coauthor = get_object_or_404(User, pk=user_id)
        course.coauthors.add(coauthor)
        return Response({'detail': f'Пользователь {coauthor.email} добавлен в соавторы курса.'},
                        status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'])
    def remove_coauthor(self, request, pk=None):
        """Удаляет пользователя из соавторов курса по user_id."""
        course = self.get_object()
        user_id = request.data.get('user_id')
        coauthor = get_object_or_404(User, pk=user_id)
        course.coauthors.remove(coauthor)
        return Response({'detail': f'Пользователь {coauthor.email} удалён из соавторов курса.'},
                        status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'])
    def transfer_ownership(self, request, pk=None):
        """Передаёт права главного автора курса другому пользователю (из числа соавторов)."""
        course = self.get_object()
        user_id = request.data.get('user_id')
        new_owner = get_object_or_404(User, pk=user_id)
        if not course.coauthors.filter(pk=new_owner.pk).exists():
            return Response(
                {'detail': 'Передать права можно только действующему соавтору курса.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        old_owner = course.owner
        course.owner = new_owner
        course.save(update_fields=['owner'])
        if old_owner:
            course.coauthors.add(old_owner)
        return Response({'detail': f'Главным автором курса назначен {new_owner.email}.'}, status=status.HTTP_200_OK)


# === УРОКИ: СПИСОК И СОЗДАНИЕ ===
class LessonListCreateAPIView(generics.ListCreateAPIView):
    """GET — список доступных уроков, POST — создание нового (запрещено модераторам)."""

    serializer_class = LessonSerializer
    pagination_class = MaterialsPagination

    def get_queryset(self):
        """Модератор видит все уроки; пользователь — свои или уроки своих/соавторских курсов."""
        if getattr(self, 'swagger_fake_view', False):
            return Lesson.objects.none()
        base_qs = Lesson.objects.select_related('course', 'owner').prefetch_related('contributors')
        user = self.request.user
        if not user.is_authenticated:
            return base_qs.none()
        if user.groups.filter(name='moderators').exists():
            return base_qs
        return base_qs.filter(
            Q(owner=user) | Q(course__owner=user) | Q(course__coauthors=user)
        ).distinct()

    def perform_create(self, serializer):
        """Привязываем создаваемый урок к текущему авторизованному пользователю."""
        serializer.save(owner=self.request.user)

    def get_permissions(self):
        """Запрещаем модераторам создавать новые уроки."""
        if self.request.method == 'POST':
            return [IsAuthenticated(), (~IsModer)()]
        return [IsAuthenticated()]


# === УРОКИ: КАРТОЧКА, ИЗМЕНЕНИЕ, УДАЛЕНИЕ ===
class LessonRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    """Работа с одним уроком по pk: модератор может смотреть и править, удалять — только автор."""

    queryset = Lesson.objects.select_related('course', 'owner').prefetch_related('contributors')
    serializer_class = LessonSerializer

    def perform_update(self, serializer):
        """При обновлении урока уведомляет подписчиков курса, если курс не обновлялся более 4 часов."""
        lesson = serializer.save()
        course = lesson.course

        if timezone.now() - course.updated_at > timedelta(hours=4):
            course.save(update_fields=['updated_at'])
            send_course_update_email.delay(course.pk)

    def get_permissions(self):
        """Модератор может просматривать и редактировать урок, но не удалять."""
        if self.request.method == 'DELETE':
            permission_classes = [IsAuthenticated, IsLessonOwnerOrCourseStaff]
        else:
            permission_classes = [IsAuthenticated, IsModer | IsLessonOwnerOrCourseStaff]
        return [permission() for permission in permission_classes]


# === ПОДПИСКА НА ОБНОВЛЕНИЯ КУРСА ===
class SubscriptionAPIView(APIView):
    """Установка или удаление подписки текущего пользователя на обновления курса."""

    permission_classes = [IsAuthenticated]

    def post(self, *args, **kwargs):
        user = self.request.user
        course_id = self.request.data.get('course_id')
        course_item = get_object_or_404(Course, pk=course_id)

        subs_item = Subscription.objects.filter(user=user, course=course_item)

        if subs_item.exists():
            subs_item.delete()
            message = 'подписка удалена'
        else:
            Subscription.objects.create(user=user, course=course_item)
            message = 'подписка добавлена'

        return Response({'message': message})
