from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics
from rest_framework.filters import OrderingFilter
from rest_framework.permissions import AllowAny, IsAuthenticated

from users.models import Payment, User
from users.permissions import IsSelfOrReadOnly
from users.serializers import (
    PaymentSerializer,
    UserPublicSerializer,
    UserRegisterSerializer,
    UserSerializer,
)


# === РЕГИСТРАЦИЯ ПОЛЬЗОВАТЕЛЯ ===
class UserCreateAPIView(generics.CreateAPIView):
    """Регистрация нового пользователя."""

    queryset = User.objects.all()
    serializer_class = UserRegisterSerializer
    permission_classes = [AllowAny]


# === СПИСОК ПОЛЬЗОВАТЕЛЕЙ ===
class UserListAPIView(generics.ListAPIView):
    """Просмотр списка пользователей (только общая публичная информация)."""

    queryset = User.objects.all()
    serializer_class = UserPublicSerializer


# === ПРОСМОТР, РЕДАКТИРОВАНИЕ И УДАЛЕНИЕ ПРОФИЛЯ ===
class UserRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    """Просмотр любого профиля, редактирование и удаление только своего."""

    queryset = User.objects.prefetch_related('payments')
    permission_classes = [IsAuthenticated, IsSelfOrReadOnly]

    def get_serializer_class(self):
        """Для своего профиля отдаём полные данные, для чужого — только общую информацию."""
        if getattr(self, 'swagger_fake_view', False):
            return UserSerializer
        if self.get_object() == self.request.user:
            return UserSerializer
        return UserPublicSerializer


# === КОНТРОЛЛЕР СПИСКА ПЛАТЕЖЕЙ ===
class PaymentListAPIView(generics.ListAPIView):
    """Вывод списка платежей с фильтрацией по курсу/уроку/способу оплаты и сортировкой по дате."""

    # подгружаем связанные объекты одним JOIN-запросом
    queryset = Payment.objects.select_related('user', 'paid_course', 'paid_lesson')
    serializer_class = PaymentSerializer
    # подключаем бэкенды фильтрации и сортировки
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    # поля для точной фильтрации (?paid_course=, ?paid_lesson=, ?payment_method=)
    filterset_fields = ('paid_course', 'paid_lesson', 'payment_method')
    # поля для сортировки (?ordering=payment_date или ?ordering=-payment_date)
    ordering_fields = ('payment_date',)
