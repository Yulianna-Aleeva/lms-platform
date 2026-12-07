from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path

# === ОСНОВНЫЕ МАРШРУТЫ ===
urlpatterns = [
    path('admin/', admin.site.urls),
]

# === РАЗДАЧА МЕДИА В РЕЖИМЕ ОТЛАДКИ ===
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
