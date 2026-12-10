from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from users.models import Payment, User


# === АДМИН-ПАНЕЛЬ ПОЛЬЗОВАТЕЛЕЙ ===
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Настройка отображения, создания и смены пароля пользователей в админ-панели."""

    list_display = ('id', 'email', 'first_name', 'last_name', 'phone', 'city', 'is_active')
    search_fields = ('email', 'first_name', 'last_name', 'phone')
    ordering = ('id',)

    # поля при редактировании существующего пользователя
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Личная информация', {'fields': ('first_name', 'last_name', 'phone', 'city', 'avatar')}),
        ('Права доступа', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Важные даты', {'fields': ('last_login', 'date_joined')}),
    )
    # поля при создании нового пользователя через админку (с автоматическим хешированием пароля)
    add_fieldsets = (
        (
            None,
            {
                'classes': ('wide',),
                'fields': ('email', 'password1', 'password2', 'first_name', 'last_name', 'phone', 'city'),
            },
        ),
    )


# === АДМИН-ПАНЕЛЬ ПЛАТЕЖЕЙ ===
@admin.register(Payment)  # регистрируем модель Payment в админке Django
class PaymentAdmin(admin.ModelAdmin):
    """Настройка отображения и фильтрации платежей в админ-панели."""

    list_display = ('id', 'user', 'paid_course', 'paid_lesson', 'amount', 'payment_method', 'payment_date')
    # подгружаем связанные объекты одним JOIN-запросом
    list_select_related = ('user', 'paid_course', 'paid_lesson')
    list_filter = ('payment_method', 'paid_course', 'paid_lesson')
    search_fields = ('user__email', 'user__first_name', 'user__last_name')
