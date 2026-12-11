import re
from urllib.parse import urlparse

from rest_framework import serializers

# === РАЗРЕШЁННЫЕ ДОМЕНЫ ДЛЯ ССЫЛОК ===
ALLOWED_DOMAINS = (
    'youtube.com',
    'youtu.be',
    # 'rutube.ru',
    # 'vkvideo.ru',
    # 'vk.com',
)


# === ВАЛИДАТОР ССЫЛОК ===
class VideoUrlValidator:
    """Проверяет, что в указанном поле используются ссылки только на разрешённые видеохостинги."""

    def __init__(self, field):
        self.field = field

    def __call__(self, attrs):
        value = attrs.get(self.field)
        if not value:
            return

        urls = re.findall(r'https?://[^\s<>"\']+', str(value))

        if not urls and '.' in str(value) and '/' in str(value) and ' ' not in str(value).strip():
            urls = [f'https://{value.strip()}']

        for url in urls:
            domain = urlparse(url).netloc.lower().removeprefix('www.')
            if domain not in ALLOWED_DOMAINS:
                raise serializers.ValidationError(
                # {self.field: 'Разрешены ссылки только на youtube.com, rutube.ru или vkvideo.ru.'}
                {self.field: 'Разрешены ссылки только на youtube.com.'}
                )
