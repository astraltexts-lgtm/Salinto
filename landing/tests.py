from django.test import TestCase
from django.urls import reverse


class LandingViewTests(TestCase):
    def test_landing_page_loads_without_login(self):
        response = self.client.get(reverse('landing:landing'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Sal')
