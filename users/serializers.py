from rest_framework import serializers

from users.models import Payment, User


# === СЕРИАЛИЗАТОР ПЛАТЕЖЕЙ ===
class PaymentSerializer(serializers.ModelSerializer):
    """Сериализатор для преобразования данных о платежах в JSON."""

    class Meta:
        model = Payment
        # выводим все поля платежа
        fields = '__all__'
        # закрываем от прямой записи через API на этапе просмотра истории
        read_only_fields = ('user', 'payment_date', 'paid_course', 'paid_lesson', 'amount', 'payment_method')


# === СЕРИАЛИЗАТОР ПРОФИЛЯ ПОЛЬЗОВАТЕЛЯ ===
class UserSerializer(serializers.ModelSerializer):
    """Сериализатор для просмотра и редактирования профиля пользователя с историей платежей.
    Преобразует данные в JSON и обратно."""

    # вложенный сериализатор для вывода всех платежей пользователя (совпадает с related_name='payments')
    payments = PaymentSerializer(many=True, read_only=True)

    class Meta:
        model = User
        # перечисляем только безопасные поля профиля и историю платежей
        fields = ('id', 'email', 'first_name', 'last_name', 'phone', 'city', 'avatar', 'payments')
