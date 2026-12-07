from django.contrib import admin

from users.models import User


# === АДМИН-ПАНЕЛЬ ПОЛЬЗОВАТЕЛЕЙ ===
@admin.register(User)  # регистрируем модель User в админке Django и привязываем к ней UserAdmin
class UserAdmin(admin.ModelAdmin):
    """Настройка отображения и поиска пользователей в админ-панели."""

    # колонки в общем списке пользователей
    list_display = ('id', 'email', 'first_name', 'last_name', 'phone', 'city', 'is_active')
    # поля, по которым работает строка поиска
    search_fields = ('email', 'first_name', 'last_name', 'phone')
