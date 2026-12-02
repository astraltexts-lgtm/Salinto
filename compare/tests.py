from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from home.models import Company, Industry


class CompareViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='compareuser', password='password123')
        self.industry = Industry.objects.create(name='IT')
        self.c1 = Company.objects.create(name='Alpha PH', industry=self.industry, location='Makati')
        self.c2 = Company.objects.create(name='Beta PH', industry=self.industry, location='BGC')

    def test_compare_requires_login(self):
        response = self.client.get(reverse('compare:compare'))
        self.assertEqual(response.status_code, 302)

    def test_compare_authenticated(self):
        self.client.login(username='compareuser', password='password123')
        response = self.client.get(reverse('compare:compare'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Alpha PH')
        self.assertContains(response, 'Beta PH')
