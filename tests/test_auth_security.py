from django.test import TestCase, override_settings
from django.urls import reverse
from django.core.cache import cache

from django.contrib.auth import get_user_model


User = get_user_model()


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class AuthSecurityTests(TestCase):
    def setUp(self):
        cache.clear()
        self.password = 'MattechStrongPass123!'
        self.user = User.objects.create_user(
            username='owner@example.com',
            email='owner@example.com',
            password=self.password,
        )

    def test_logout_is_post_only(self):
        self.client.force_login(self.user)

        response_get = self.client.get(reverse('showcase:logout'))
        self.assertEqual(response_get.status_code, 405)

        response_post = self.client.post(reverse('showcase:logout'), {'confirm_logout': '1'})
        self.assertEqual(response_post.status_code, 302)
        self.assertEqual(response_post.url, reverse('showcase:home'))

    def test_logout_requires_confirmation_flag(self):
        self.client.force_login(self.user)

        response_post = self.client.post(reverse('showcase:logout'))
        self.assertEqual(response_post.status_code, 302)
        self.assertEqual(response_post.url, reverse('showcase:home'))
        self.assertEqual(str(self.client.session.get('_auth_user_id')), str(self.user.pk))

    def test_logout_unauthenticated_does_not_fail(self):
        response_post = self.client.post(reverse('showcase:logout'), {'confirm_logout': '1'})
        self.assertEqual(response_post.status_code, 302)
        self.assertEqual(response_post.url, reverse('showcase:home'))

    def test_login_blocks_after_max_failed_attempts(self):
        login_url = reverse('showcase:login')

        for _ in range(5):
            response = self.client.post(
                login_url,
                {
                    'username': 'owner@example.com',
                    'password': 'bad-password',
                },
                follow=True,
            )
            self.assertContains(response, 'Correo o contraseña incorrectos.', status_code=200)

        blocked_response = self.client.post(
            login_url,
            {
                'username': 'owner@example.com',
                'password': 'bad-password',
            },
            follow=True,
        )
        self.assertContains(
            blocked_response,
            'Has superado el número de intentos permitidos.',
            status_code=200,
        )

    def test_login_success_clears_throttle_counter(self):
        login_url = reverse('showcase:login')

        self.client.post(
            login_url,
            {
                'username': 'owner@example.com',
                'password': 'bad-password',
            },
            follow=True,
        )

        success_response = self.client.post(
            login_url,
            {
                'username': 'owner@example.com',
                'password': self.password,
            },
            follow=True,
        )
        self.assertEqual(success_response.status_code, 200)
        self.assertEqual(str(self.client.session.get('_auth_user_id')), str(self.user.pk))

        self.client.logout()

        post_success_fail = self.client.post(
            login_url,
            {
                'username': 'owner@example.com',
                'password': 'bad-password',
            },
            follow=True,
        )
        self.assertNotContains(post_success_fail, 'Has superado el número de intentos permitidos.')
        self.assertContains(post_success_fail, 'Correo o contraseña incorrectos.', status_code=200)
