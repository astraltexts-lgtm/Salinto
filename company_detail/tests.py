from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from home.models import Company, CompanyFollow, EmploymentType, Industry


class CompanyDetailTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='detailuser',
            email='detail@salinto.ph',
            password='password123',
        )
        self.industry = Industry.objects.create(name='Technology')
        self.etype = EmploymentType.objects.create(name='Direct hire')
        self.company = Company.objects.create(
            name='Detail Corp PH',
            industry=self.industry,
            location='Taguig City',
        )
        self.company.employment_types.add(self.etype)

    def test_company_detail_view(self):
        self.client.login(username='detailuser', password='password123')
        response = self.client.get(reverse('company_detail:company_detail', args=[self.company.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Detail Corp PH')
        self.assertContains(response, 'Write a Review')

    def test_toggle_follow_view(self):
        self.client.login(username='detailuser', password='password123')
        url = reverse('company_detail:toggle_follow', args=[self.company.pk])

        res = self.client.post(url, follow=True)
        self.assertEqual(res.status_code, 200)
        self.assertTrue(CompanyFollow.objects.filter(user=self.user, company=self.company).exists())

        res = self.client.post(url, follow=True)
        self.assertEqual(res.status_code, 200)
        self.assertFalse(CompanyFollow.objects.filter(user=self.user, company=self.company).exists())
