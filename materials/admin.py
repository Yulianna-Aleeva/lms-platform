from django.contrib import admin

from materials.models import Course, Lesson


# === АДМИН-ПАНЕЛЬ КУРСОВ ===
@admin.register(Course)  # регистрируем модель Course в админке Django
class CourseAdmin(admin.ModelAdmin):
    """Настройка отображения курсов в админ-панели."""

    # колонки в списке курсов
    list_display = ('title', 'owner', 'updated_at')
    # оптимизация запроса к связанной таблице владельца
    list_select_related = ('owner',)
    # фильтр в боковой панели
    list_filter = ('owner',)
    # виджет-фильтр для соавторов (вместо двойного списка)
    filter_horizontal = ('coauthors',)
    # свежие курсы сверху
    ordering = ('-updated_at',)
    # поля для поиска в админке
    search_fields = ('title', 'description')
    # клик по названию открывает страницу курса
    list_display_links = ('title',)


# === АДМИН-ПАНЕЛЬ УРОКОВ ===
@admin.register(Lesson)  # регистрируем модель Lesson в админке Django
class LessonAdmin(admin.ModelAdmin):
    """Настройка отображения уроков в админ-панели."""

    # колонки в списке уроков
    list_display = ('title', 'course', 'owner')
    # оптимизация запросов к связанным таблицам курса и владельца
    list_select_related = ('course', 'owner')
    # фильтр в боковой панели по курсам
    list_filter = ('course',)
    # поля для поиска в админке
    search_fields = ('title', 'description')
    # клик по названию открывает страницу урока
    list_display_links = ('title',)
