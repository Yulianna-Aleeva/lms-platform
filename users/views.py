import stripe
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, serializers, status
from rest_framework.filters import OrderingFilter
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from users.models import Payment, User
from users.permissions import IsSelfOrReadOnly
from users.serializers import (
    PaymentCreateSerializer,
    PaymentSerializer,
    UserPublicSerializer,
    UserRegisterSerializer,
    UserSerializer,
)
from users.services import (
    create_stripe_price,
    create_stripe_product,
    create_stripe_session,
    retrieve_stripe_session,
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


# === КОНТРОЛЛЕР СОЗДАНИЯ ПЛАТЕЖА ЧЕРЕЗ STRIPE ===
class PaymentCreateAPIView(generics.CreateAPIView):
    """Создание платежа за курс или урок с генерацией сессии и ссылки на оплату в Stripe."""

    queryset = Payment.objects.all()
    serializer_class = PaymentCreateSerializer

    def perform_create(self, serializer):
        payment = serializer.save(user=self.request.user)
        target = payment.paid_course or payment.paid_lesson
        product_name = target.title if target else f'Платёж #{payment.pk}'

        try:
            product_id = create_stripe_product(product_name)
            price_id = create_stripe_price(payment.amount, product_id)
            session_id, payment_link = create_stripe_session(price_id)
        except stripe.StripeError as exc:
            raise serializers.ValidationError(
                {'detail': f'Ошибка платёжного сервиса Stripe: {exc.user_message or str(exc)}'})

        payment.stripe_session_id = session_id
        payment.payment_link = payment_link
        payment.save(update_fields=['stripe_session_id', 'payment_link'])


# === КОНТРОЛЛЕР ПРОВЕРКИ СТАТУСА ПЛАТЕЖА В STRIPE ===
class PaymentStatusAPIView(APIView):
    """Проверка актуального статуса сессии оплаты в Stripe и синхронизация с моделью Payment."""

    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        if request.user.groups.filter(name='moderators').exists():
            payment = get_object_or_404(Payment, pk=pk)
        else:
            payment = get_object_or_404(Payment, pk=pk, user=request.user)

        if not payment.stripe_session_id:
            return Response(
                {'detail': 'Для данного платежа не создана сессия оплаты в Stripe.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            payment_status = retrieve_stripe_session(payment.stripe_session_id)
        except stripe.StripeError as exc:
            return Response(
                {'detail': f'Ошибка платёжного сервиса Stripe: {exc.user_message or str(exc)}'},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        payment.payment_status = payment_status
        payment.save(update_fields=['payment_status'])

        return Response(
            {
                'payment_id': payment.pk,
                'stripe_session_id': payment.stripe_session_id,
                'payment_status': payment.payment_status,
            },
            status=status.HTTP_200_OK,
        )
