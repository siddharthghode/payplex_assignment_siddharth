import os
from unittest.mock import patch

from django.test import SimpleTestCase


class ApplicationEndpointsTests(SimpleTestCase):
    def test_home_endpoint_returns_welcome_message(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('message', data)
        self.assertIn('app', data)
        self.assertIn('environment', data)
        self.assertIn('version', data)
        self.assertIn('hostname', data)

    def test_home_endpoint_uses_env_configuration(self):
        with patch.dict(
            os.environ,
            {
                'APP_NAME': 'Custom Test App',
                'APP_ENV': 'testing',
                'APP_VERSION': '2.0.0',
            },
        ):
            response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['message'], 'Welcome to Custom Test App')
        self.assertEqual(data['app'], 'Custom Test App')
        self.assertEqual(data['environment'], 'testing')
        self.assertEqual(data['version'], '2.0.0')

    def test_health_endpoint_returns_healthy(self):
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['status'], 'healthy')

    def test_health_endpoint_with_trailing_slash(self):
        response = self.client.get('/health/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['status'], 'healthy')

    def test_endpoints_reject_post_requests(self):
        self.assertEqual(self.client.post('/').status_code, 405)
        self.assertEqual(self.client.post('/health').status_code, 405)
