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


# === СЕРИАЛИЗАТОР ПЛАТЕЖЕЙ ===
class PaymentSerializer(serializers.ModelSerializer):
    """Сериализатор для преобразования данных о платежах в JSON."""

    class Meta:
        model = Payment
        # выводим все поля платежа
        fields = '__all__'
        # закрываем от прямой записи через API на этапе просмотра истории
        read_only_fields = ('user', 'payment_date', 'paid_course', 'paid_lesson', 'amount', 'payment_method')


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
