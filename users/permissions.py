from rest_framework.permissions import SAFE_METHODS, BasePermission


# === ПРАВО НА ПРОСМОТР ВСЕХ ПОЛЬЗОВАТЕЛЕЙ И РЕДАКТИРОВАНИЕ ТОЛЬКО СВОЕГО ПРОФИЛЯ ===
class IsSelfOrReadOnly(BasePermission):
    """Разрешает безопасные запросы (GET, HEAD, OPTIONS) всем авторизованным пользователям,
    а изменение и удаление профиля — только самому владельцу аккаунта."""

    def has_object_permission(self, request, view, obj):
        # для просмотра разрешаем доступ любому авторизованному пользователю
        if request.method in SAFE_METHODS:
            return True
        # изменение/удаление профиля принадлежащему пользователю
        return obj == request.user
