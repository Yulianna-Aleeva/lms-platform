from django.contrib import admin

from users.models import Payment, User


# === АДМИН-ПАНЕЛЬ ПОЛЬЗОВАТЕЛЕЙ ===
@admin.register(User)  # регистрируем модель User в админке Django и привязываем к ней UserAdmin
class UserAdmin(admin.ModelAdmin):
    """Настройка отображения и поиска пользователей в админ-панели."""

    # колонки в общем списке пользователей
    list_display = ('id', 'email', 'first_name', 'last_name', 'phone', 'city', 'is_active')
    # поля, по которым работает строка поиска
    search_fields = ('email', 'first_name', 'last_name', 'phone')


# === АДМИН-ПАНЕЛЬ ПЛАТЕЖЕЙ ===
@admin.register(Payment)  # регистрируем модель Payment в админке Django
class PaymentAdmin(admin.ModelAdmin):
    """Настройка отображения и фильтрации платежей в админ-панели."""

    list_display = ('id', 'user', 'paid_course', 'paid_lesson', 'amount', 'payment_method', 'payment_date')
    # подгружаем связанные объекты одним JOIN-запросом
    list_select_related = ('user', 'paid_course', 'paid_lesson')
    list_filter = ('payment_method', 'paid_course', 'paid_lesson')
    search_fields = ('user__email',)
