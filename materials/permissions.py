from rest_framework.permissions import BasePermission


# === ПРОВЕРКА ПРИНАДЛЕЖНОСТИ К ГРУППЕ МОДЕРАТОРОВ ===
class IsModer(BasePermission):
    """Проверяет, входит ли пользователь в группу модераторов платформы."""

    message = 'Доступ разрешён только модераторам.'

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.groups.filter(name='moderators').exists())


# === ПРОВЕРКА ГЛАВНОГО АВТОРА (ВЛАДЕЛЬЦА) КУРСА ===
class IsCourseOwner(BasePermission):
    """Проверяет, является ли пользователь главным автором (владельцем) курса."""

    message = 'Действие доступно только главному автору курса.'

    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user


# === ПРОВЕРКА ВЛАДЕЛЬЦА ИЛИ СОАВТОРА КУРСА ===
class IsCourseOwnerOrCoauthor(BasePermission):
    """Разрешает доступ главному автору курса или участнику команды соавторов курса."""

    message = 'Доступ разрешён только автору или соавторам курса.'

    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user or obj.coauthors.filter(pk=request.user.pk).exists()


# === ПРОВЕРКА ДОСТУПА К УРОКУ (АВТОР УРОКА, ГЛАВНЫЙ АВТОР КУРСА ИЛИ СОАВТОР КУРСА) ===
class IsLessonOwnerOrCourseStaff(BasePermission):
    """Разрешает доступ автору урока, главному автору курса или соавтору курса."""

    message = 'Доступ разрешён только автору урока или команде авторов курса.'

    def has_object_permission(self, request, view, obj):
        return (
            obj.owner == request.user
            or obj.course.owner == request.user
            or obj.course.coauthors.filter(pk=request.user.pk).exists()
        )
