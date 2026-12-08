from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics
from rest_framework.filters import OrderingFilter

from users.models import Payment, User
from users.serializers import PaymentSerializer, UserSerializer


# === КОНТРОЛЛЕР ПРОФИЛЯ ПОЛЬЗОВАТЕЛЯ ===
class UserRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    """Просмотр (GET) и редактирование (PUT/PATCH) профиля пользователя.
    Использован RetrieveUpdateAPIView (расширение UpdateAPIView), чтобы удобно видеть текущие данные перед правкой."""

    # подгружаем связанные платежи пакетным запросом
    queryset = User.objects.prefetch_related('payments')
    # сериализатор с безопасным набором полей профиля и историей платежей
    serializer_class = UserSerializer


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
