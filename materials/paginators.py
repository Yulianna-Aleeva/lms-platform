from rest_framework.pagination import PageNumberPagination


# === ПАГИНАТОР ДЛЯ КУРСОВ И УРОКОВ ===
class MaterialsPagination(PageNumberPagination):
    """Постраничный вывод курсов и уроков с возможностью настройки размера страницы клиентом."""

    page_size = 5
    page_size_query_param = 'page_size'
    max_page_size = 50
