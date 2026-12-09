"""
Маршруты (URL) приложения materials.
- DefaultRouter автоматически создаёт стандартные маршруты для ViewSet (список и детальную карточку).
  Бонусом формирует корневую страницу Api Root со списком зарегистрированных ресурсов.
- Generic-контроллеры подключаются вручную через path() и метод .as_view().
- app_name задаёт пространство имён (namespace) для изоляции маршрутов приложения.
"""

from django.urls import path
from rest_framework.routers import DefaultRouter

from materials.views import (
    CourseViewSet,
    LessonListCreateAPIView,
    LessonRetrieveUpdateDestroyAPIView,
    SubscriptionAPIView,
)

app_name = 'materials'

# === РОУТЕР ДЛЯ VIEWSET (КУРСЫ) ===
router = DefaultRouter()
router.register(r'courses', CourseViewSet, basename='courses')

# === МАРШРУТЫ ПРИЛОЖЕНИЯ MATERIALS ===
urlpatterns = [
    path('lessons/', LessonListCreateAPIView.as_view(), name='lesson_list'),
    path('lessons/<int:pk>/', LessonRetrieveUpdateDestroyAPIView.as_view(), name='lesson_detail'),
    path('subscriptions/', SubscriptionAPIView.as_view(), name='subscription_toggle'),
] + router.urls
