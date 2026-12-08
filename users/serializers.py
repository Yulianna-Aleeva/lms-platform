from rest_framework import serializers

from users.models import User


# === СЕРИАЛИЗАТОР ПРОФИЛЯ ПОЛЬЗОВАТЕЛЯ ===
class UserSerializer(serializers.ModelSerializer):
    """Сериализатор для просмотра и редактирования профиля пользователя.
    Преобразует данные в JSON и обратно."""

    class Meta:
        model = User
        # перечисляем только безопасные поля профиля, чтобы исключить утечку данных
        fields = ('id', 'email', 'first_name', 'last_name', 'phone', 'city', 'avatar')
