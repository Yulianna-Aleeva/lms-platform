from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from users.models import Payment, User


# === СЕРИАЛИЗАТОР РЕГИСТРАЦИИ ПОЛЬЗОВАТЕЛЯ ===
class UserRegisterSerializer(serializers.ModelSerializer):
    """Сериализатор создания нового пользователя с проверкой уникальности email и хешированием пароля."""

    email = serializers.EmailField(
        validators=[
            UniqueValidator(
                queryset=User.objects.all(),
                message='Пользователь с таким email уже зарегистрирован.',
            )
        ]
    )
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ('id', 'email', 'password', 'first_name', 'last_name', 'phone', 'city', 'avatar')

    def create(self, validated_data):
        """Создаёт пользователя через менеджер create_user, чтобы пароль захешировался."""
        return User.objects.create_user(**validated_data)


# === СЕРИАЛИЗАТОР ПРОСМОТРА ПЛАТЕЖЕЙ ===
class PaymentSerializer(serializers.ModelSerializer):
    """Сериализатор для преобразования данных о платежах в JSON."""

    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = (
            'user',
            'payment_date',
            'paid_course',
            'paid_lesson',
            'amount',
            'payment_method',
            'stripe_session_id',
            'payment_link',
            'payment_status',
        )


# === СЕРИАЛИЗАТОР СОЗДАНИЯ ПЛАТЕЖА ЧЕРЕЗ STRIPE ===
class PaymentCreateSerializer(serializers.ModelSerializer):
    """Сериализатор создания платежа за курс или урок с генерацией ссылки на оплату Stripe."""

    class Meta:
        model = Payment
        fields = (
            'id',
            'user',
            'payment_date',
            'paid_course',
            'paid_lesson',
            'amount',
            'payment_method',
            'stripe_session_id',
            'payment_link',
            'payment_status',
        )
        read_only_fields = (
            'id',
            'user',
            'payment_date',
            'stripe_session_id',
            'payment_link',
            'payment_status',
        )

    def validate(self, attrs):
        """Проверяет, что указан ровно один объект оплаты (курс или урок) и корректная сумма."""
        paid_course = attrs.get('paid_course')
        paid_lesson = attrs.get('paid_lesson')
        amount = attrs.get('amount')

        if not paid_course and not paid_lesson:
            raise serializers.ValidationError(
                'Необходимо указать оплачиваемый курс (paid_course) или урок (paid_lesson).')
        if paid_course and paid_lesson:
            raise serializers.ValidationError('Нельзя оплатить курс и отдельный урок одновременно.')
        if amount is None or amount <= 0:
            raise serializers.ValidationError({'amount': 'Сумма оплаты должна быть больше нуля.'})

        return attrs


# === ПОЛНЫЙ СЕРИАЛИЗАТОР ПРОФИЛЯ (ДЛЯ ВЛАДЕЛЬЦА АККАУНТА) ===
class UserSerializer(serializers.ModelSerializer):
    """Полный сериализатор профиля для просмотра и редактирования собственных данных."""

    payments = PaymentSerializer(many=True, read_only=True)

    class Meta:
        model = User
        fields = ('id', 'email', 'first_name', 'last_name', 'phone', 'city', 'avatar', 'payments')


# === ПУБЛИЧНЫЙ СЕРИАЛИЗАТОР ПРОФИЛЯ (ДЛЯ ПРОСМОТРА ЧУЖОГО ПРОФИЛЯ) ===
class UserPublicSerializer(serializers.ModelSerializer):
    """Урезанный сериализатор для просмотра чужого профиля."""

    class Meta:
        model = User
        fields = ('id', 'email', 'first_name', 'phone', 'city', 'avatar')
