from datetime import timedelta
from unittest.mock import patch

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from materials.models import Course, Lesson
from users.models import Payment, User


# === ТЕСТЫ ПОЛЬЗОВАТЕЛЕЙ, АВТОРИЗАЦИИ И ПЛАТЕЖЕЙ ===
class UsersAPITestCase(APITestCase):
    """Тестирование регистрации, JWT-токенов, приватного/публичного профиля, платежей и Stripe."""

    def setUp(self):
        self.user = User.objects.create_user(
            email='user1@test.ru',
            password='Password123',
            first_name='Анна',
            last_name='Смирнова',
        )
        self.other_user = User.objects.create_user(
            email='user2@test.ru',
            password='Password123',
            first_name='Иван',
            last_name='Петров',
        )
        self.course = Course.objects.create(title='Курс 1', owner=self.user)
        self.lesson = Lesson.objects.create(title='Урок 1', course=self.course, owner=self.user)

        now = timezone.now()
        # Более ранний платёж за курс (переводом)
        self.payment_course = Payment.objects.create(
            user=self.user,
            payment_date=now - timedelta(days=2),
            paid_course=self.course,
            amount='1300.00',
            payment_method='transfer',
        )
        # Более поздний платёж за урок (наличными)
        self.payment_lesson = Payment.objects.create(
            user=self.user,
            payment_date=now,
            paid_lesson=self.lesson,
            amount='1300.00',
            payment_method='cash',
        )

    def test_user_registration_and_jwt_token(self):
        """Тестирование регистрации и получения пары JWT-токенов."""
        reg_url = reverse('users:user_register')
        response = self.client.post(reg_url, {'email': 'new@test.ru', 'password': 'Password123'})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        dup_resp = self.client.post(reg_url, {'email': 'new@test.ru', 'password': 'Password123'})
        self.assertEqual(dup_resp.status_code, status.HTTP_400_BAD_REQUEST)

        token_url = reverse('users:token_obtain_pair')
        token_resp = self.client.post(token_url, {'email': 'new@test.ru', 'password': 'Password123'})
        self.assertEqual(token_resp.status_code, status.HTTP_200_OK)
        self.assertIn('access', token_resp.data)

    def test_profile_privacy_and_permissions(self):
        """Тестирование просмотра своего/чужого профиля и запрета чужого редактирования."""
        self.client.force_authenticate(user=self.user)

        own_url = reverse('users:user_profile', kwargs={'pk': self.user.pk})
        own_resp = self.client.get(own_url)
        self.assertEqual(own_resp.status_code, status.HTTP_200_OK)
        self.assertIn('last_name', own_resp.data)
        self.assertIn('payments', own_resp.data)

        other_url = reverse('users:user_profile', kwargs={'pk': self.other_user.pk})
        other_resp = self.client.get(other_url)
        self.assertEqual(other_resp.status_code, status.HTTP_200_OK)
        self.assertNotIn('last_name', other_resp.data)
        self.assertNotIn('payments', other_resp.data)

        patch_resp = self.client.patch(other_url, {'first_name': 'Чужое имя'})
        self.assertEqual(patch_resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_payments_access_filtering_and_ordering(self):
        """Тестирование прав доступа, всех вариантов фильтрации и сортировки платежей."""
        url = reverse('users:payment_list')

        # 1. Анонимный пользователь получает 401
        anon_resp = self.client.get(url)
        self.assertEqual(anon_resp.status_code, status.HTTP_401_UNAUTHORIZED)

        self.client.force_authenticate(user=self.user)

        # 2. Фильтрация по способу оплаты (payment_method)
        method_resp = self.client.get(url, {'payment_method': 'transfer'})
        self.assertEqual(method_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(method_resp.data), 1)
        self.assertEqual(method_resp.data[0]['id'], self.payment_course.pk)

        # 3. Фильтрация по курсу (paid_course)
        course_resp = self.client.get(url, {'paid_course': self.course.pk})
        self.assertEqual(course_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(course_resp.data), 1)
        self.assertEqual(course_resp.data[0]['id'], self.payment_course.pk)

        # 4. Фильтрация по уроку (paid_lesson)
        lesson_resp = self.client.get(url, {'paid_lesson': self.lesson.pk})
        self.assertEqual(lesson_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(lesson_resp.data), 1)
        self.assertEqual(lesson_resp.data[0]['id'], self.payment_lesson.pk)

        # 5. Сортировка по возрастанию даты (от старых к новым)
        asc_resp = self.client.get(url, {'ordering': 'payment_date'})
        self.assertEqual(asc_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(
            [item['id'] for item in asc_resp.data],
            [self.payment_course.pk, self.payment_lesson.pk],
        )

        # 6. Сортировка по убыванию даты (от новых к старым)
        desc_resp = self.client.get(url, {'ordering': '-payment_date'})
        self.assertEqual(desc_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(
            [item['id'] for item in desc_resp.data],
            [self.payment_lesson.pk, self.payment_course.pk],
        )

    @patch('users.services.stripe.checkout.Session.retrieve')
    @patch('users.services.stripe.checkout.Session.create')
    @patch('users.services.stripe.Price.create')
    @patch('users.services.stripe.Product.create')
    def test_stripe_payment_create_and_status(self, mock_product, mock_price, mock_session, mock_retrieve):
        """Тестирование создания платежа через Stripe, перевода в копейки и проверки статуса."""
        mock_product.return_value = {'id': 'prod_test_123'}
        mock_price.return_value = {'id': 'price_test_123'}
        mock_session.return_value = {'id': 'cs_test_123', 'url': 'https://stripe.com'}
        mock_retrieve.return_value = {'payment_status': 'paid'}

        self.client.force_authenticate(user=self.user)
        create_url = reverse('users:payment_create')

        # 1. Ошибка валидации: не передан ни курс, ни урок
        bad_resp = self.client.post(create_url, {'amount': '5000.00'})
        self.assertEqual(bad_resp.status_code, status.HTTP_400_BAD_REQUEST)

        # 2. Успешное создание платежа за курс
        response = self.client.post(
            create_url,
            {'paid_course': self.course.pk, 'amount': '5000.00', 'payment_method': 'transfer'},
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['stripe_session_id'], 'cs_test_123')
        self.assertIn('https://stripe.com', response.data['payment_link'])

        # Проверяем, что сумма передана в Stripe в копейках (5000 * 100)
        mock_price.assert_called_once_with(currency='rub', unit_amount=500000, product='prod_test_123')

        # 3. Проверка статуса платежа через Stripe (доп. задание *)
        payment_id = response.data['id']
        status_url = reverse('users:payment_status', kwargs={'pk': payment_id})
        status_resp = self.client.get(status_url)
        self.assertEqual(status_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(status_resp.data['payment_status'], 'paid')

        # Проверяем, что статус синхронизировался в БД
        payment = Payment.objects.get(pk=payment_id)
        self.assertEqual(payment.payment_status, 'paid')

    def test_deactivate_inactive_users_task(self):
        """Тестирование периодической задачи блокировки пользователей, не входивших более 30 дней."""
        from users.tasks import deactivate_inactive_users

        now = timezone.now()
        # Пользователь 1 входил 35 дней назад -> должен быть заблокирован
        self.user.last_login = now - timedelta(days=35)
        self.user.save(update_fields=['last_login'])

        # Пользователь 2 входил 5 дней назад -> должен остаться активным
        self.other_user.last_login = now - timedelta(days=5)
        self.other_user.save(update_fields=['last_login'])

        deactivated_count = deactivate_inactive_users()
        self.assertEqual(deactivated_count, 1)

        self.user.refresh_from_db()
        self.other_user.refresh_from_db()
        self.assertFalse(self.user.is_active)
        self.assertTrue(self.other_user.is_active)
