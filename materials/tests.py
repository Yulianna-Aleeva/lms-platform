from django.contrib.auth.models import Group
from django.urls import reverse
from django.utils import timezone

from rest_framework import status
from rest_framework.test import APITestCase
from unittest.mock import patch

from datetime import timedelta
from materials.models import Course, Lesson, Subscription
from users.models import User


# === ТЕСТЫ КУРСОВ, УРОКОВ, ВАЛИДАЦИИ, ПРАВ ДОСТУПА И ПОДПИСОК ===
class MaterialsAPITestCase(APITestCase):
    """Тестирование CRUD курсов и уроков, валидатора ссылок, подписок и ролей пользователей."""

    def setUp(self):
        self.owner = User.objects.create_user(email='owner@test.ru', password='Password123')
        self.other_user = User.objects.create_user(email='other@test.ru', password='Password123')
        self.coauthor = User.objects.create_user(email='coauthor@test.ru', password='Password123')
        self.moderator = User.objects.create_user(email='moder@test.ru', password='Password123')

        moder_group, _ = Group.objects.get_or_create(name='moderators')
        self.moderator.groups.add(moder_group)

        self.course = Course.objects.create(
            title='Базовый курс по Python',
            description='Описание курса',
            owner=self.owner,
        )
        self.course.coauthors.add(self.coauthor)

        self.lesson = Lesson.objects.create(
            title='Урок 1: Введение',
            description='Текст урока',
            video_url='https://youtube.com',
            course=self.course,
            owner=self.owner,
        )

    def test_lesson_crud_owner(self):
        """Тестирование полного CRUD уроков от имени владельца и проверки только YouTube-ссылок."""
        self.client.force_authenticate(user=self.owner)
        list_url = reverse('materials:lesson_list')

        # 1. Создание с разрешённой ссылкой youtube.com
        data = {
            'title': 'Урок 2: Модели',
            'description': 'Описание второго урока',
            'video_url': 'https://youtube.com',
            'course': self.course.pk,
        }
        response = self.client.post(list_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Lesson.objects.count(), 2)

        # Запрещённые ссылки (rutube.ru / vkvideo.ru) возвращают 400
        for bad_url in ('https://rutube.ru', 'https://vkvideo.ru'):
            bad_resp = self.client.post(
                list_url,
                {'title': 'Невалидный урок', 'video_url': bad_url, 'course': self.course.pk},
            )
            self.assertEqual(bad_resp.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertIn('video_url', bad_resp.data)

        # 2. Список с пагинацией (GET)
        response = self.client.get(list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 2)

        # 3. Просмотр одного урока (GET)
        detail_url = reverse('materials:lesson_detail', kwargs={'pk': self.lesson.pk})
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], self.lesson.title)

        # 4. Обновление урока (PATCH)
        response = self.client.patch(detail_url, {'title': 'Обновлённый урок 1'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Обновлённый урок 1')

        # 5. Удаление урока владельцем (DELETE -> 204)
        response = self.client.delete(detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Lesson.objects.count(), 1)

    def test_lesson_invalid_video_url(self):
        """Тестирование ошибки валидации при передаче запрещённой ссылки."""
        self.client.force_authenticate(user=self.owner)
        list_url = reverse('materials:lesson_list')
        data = {
            'title': 'Урок с плохой ссылкой',
            'video_url': 'https://example.com',
            'course': self.course.pk,
        }
        response = self.client.post(list_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('video_url', response.data)

    def test_permissions_other_user_and_anonymous(self):
        """Тестирование запрета доступа для анонима и постороннего пользователя к урокам и курсам."""
        lesson_url = reverse('materials:lesson_detail', kwargs={'pk': self.lesson.pk})
        course_url = reverse('materials:courses-detail', kwargs={'pk': self.course.pk})

        # Анонимный пользователь получает 401
        self.assertEqual(self.client.get(lesson_url).status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(self.client.get(course_url).status_code, status.HTTP_401_UNAUTHORIZED)

        # Посторонний пользователь получает 403 при попытке просмотра, правки и удаления чужого урока
        self.client.force_authenticate(user=self.other_user)
        self.assertEqual(self.client.get(lesson_url).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.patch(lesson_url, {'title': 'Взлом'}).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.delete(lesson_url).status_code, status.HTTP_403_FORBIDDEN)

        # Чужой курс отфильтрован из выборки пользователя, поэтому сервер возвращает 404
        self.assertEqual(self.client.get(course_url).status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(self.client.patch(course_url, {'title': 'Взлом курса'}).status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(self.client.delete(course_url).status_code, status.HTTP_404_NOT_FOUND)

    def test_permissions_moderator(self):
        """Тестирование прав модератора для уроков и курсов."""
        self.client.force_authenticate(user=self.moderator)
        lesson_list = reverse('materials:lesson_list')
        lesson_detail = reverse('materials:lesson_detail', kwargs={'pk': self.lesson.pk})
        course_list = reverse('materials:courses-list')
        course_detail = reverse('materials:courses-detail', kwargs={'pk': self.course.pk})

        # Уроки: создание и удаление запрещены (403), просмотр и правка разрешены (200)
        self.assertEqual(
            self.client.post(lesson_list, {'title': 'Новый', 'course': self.course.pk}).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(self.client.get(lesson_detail).status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.patch(lesson_detail, {'title': 'Правка модератора'}).status_code,
                         status.HTTP_200_OK)
        self.assertEqual(self.client.delete(lesson_detail).status_code, status.HTTP_403_FORBIDDEN)

        # Курсы: создание и удаление запрещены (403), просмотр и правка разрешены (200)
        self.assertEqual(self.client.post(course_list, {'title': 'Курс модератора'}).status_code,
                         status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.get(course_detail).status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.patch(course_detail, {'title': 'Курс изменён модератором'}).status_code,
                         status.HTTP_200_OK)
        self.assertEqual(self.client.delete(course_detail).status_code, status.HTTP_403_FORBIDDEN)

    def test_coauthor_checkbox_logic(self):
        """Тестирование осознанной галочки соавторства is_coauthor при редактировании урока."""
        self.client.force_authenticate(user=self.coauthor)
        detail_url = reverse('materials:lesson_detail', kwargs={'pk': self.lesson.pk})

        response = self.client.patch(detail_url, {'title': 'Правка соавтора', 'is_coauthor': True})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn(self.coauthor.pk, response.data['contributors'])

    def test_subscription_toggle_and_course_flag(self):
        """Тестирование добавления/удаления подписки и флага is_subscribed в карточке курса."""
        self.client.force_authenticate(user=self.owner)
        sub_url = reverse('materials:subscription_toggle')
        course_url = reverse('materials:courses-detail', kwargs={'pk': self.course.pk})

        course_resp = self.client.get(course_url)
        self.assertFalse(course_resp.data['is_subscribed'])

        response = self.client.post(sub_url, {'course_id': self.course.pk})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['message'], 'подписка добавлена')
        self.assertTrue(Subscription.objects.filter(user=self.owner, course=self.course).exists())

        course_resp = self.client.get(course_url)
        self.assertTrue(course_resp.data['is_subscribed'])

        response = self.client.post(sub_url, {'course_id': self.course.pk})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['message'], 'подписка удалена')
        self.assertFalse(Subscription.objects.filter(user=self.owner, course=self.course).exists())

    def test_subscription_course_not_found(self):
        """Тестирование возврата 404 при попытке подписки на несуществующий курс."""
        self.client.force_authenticate(user=self.owner)
        response = self.client.post(
            reverse('materials:subscription_toggle'),
            {'course_id': 999999},
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_courses_crud_nested_lessons_and_coauthors(self):
        """Тестирование вывода lessons_count, вложенных уроков, CRUD курсов и соавторов."""
        self.client.force_authenticate(user=self.owner)
        detail_url = reverse('materials:courses-detail', kwargs={'pk': self.course.pk})

        # Проверяем lessons_count и вложенный список lessons в ответе курса
        detail_resp = self.client.get(detail_url)
        self.assertEqual(detail_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(detail_resp.data['lessons_count'], 1)
        self.assertEqual(len(detail_resp.data['lessons']), 1)
        self.assertEqual(detail_resp.data['lessons'][0]['title'], self.lesson.title)

        # Создание нового курса и добавление соавтора
        list_url = reverse('materials:courses-list')
        response = self.client.post(list_url, {'title': 'Новый курс', 'description': 'Описание'})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        new_course_id = response.data['id']

        add_url = reverse('materials:courses-add-coauthor', kwargs={'pk': new_course_id})
        response = self.client.post(add_url, {'user_id': self.other_user.pk})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    @patch('materials.views.send_course_update_email.delay')
    def test_course_update_triggers_email_after_4_hours(self, mock_delay):
        """Тестирование вызова рассылки только если курс не обновлялся более 4 часов."""
        self.client.force_authenticate(user=self.owner)
        course_url = reverse('materials:courses-detail', kwargs={'pk': self.course.pk})
        lesson_url = reverse('materials:lesson_detail', kwargs={'pk': self.lesson.pk})

        # 1. Курс только что создан (< 4 часов) — задача не вызывается
        self.client.patch(course_url, {'title': 'Свежее обновление курса'})
        mock_delay.assert_not_called()

        # 2. Сдвигаем updated_at курса на 5 часов назад (> 4 часов) — задача вызывается
        Course.objects.filter(pk=self.course.pk).update(updated_at=timezone.now() - timedelta(hours=5))
        self.client.patch(lesson_url, {'title': 'Обновление урока спустя 5 часов'})
        mock_delay.assert_called_once_with(self.course.pk)

    def test_send_course_update_email_task(self):
        """Тестирование самой Celery-задачи отправки писем подписчикам курса."""
        from django.core import mail
        from materials.tasks import send_course_update_email

        Subscription.objects.create(user=self.other_user, course=self.course)
        send_course_update_email(self.course.pk)

        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(self.other_user.email, mail.outbox[0].to)
