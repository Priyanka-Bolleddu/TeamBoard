from django.test import TestCase
from django.contrib.auth.models import User

from rest_framework.test import APIClient

from .models import Company, KBEntry, QueryLog


class TeamBoardAPITests(TestCase):

    def setUp(self):

        self.client = APIClient()

        self.user = User.objects.create_user(
            username="testclient",
            password="testpass123",
            email="test@example.com"
        )

        self.company = self.user.company
        self.company.company_name = "Test Company"
        self.company.save()

        self.entry = KBEntry.objects.create(
            question="What is Django?",
            answer="Django is a Python web framework.",
            category="framework"
        )

    def authenticate(self):

        response = self.client.post(
            "/api/auth/login/",
            {
                "username": "testclient",
                "password": "testpass123"
            },
            format="json"
        )

        token = response.data["access"]

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

    def test_registration(self):

        response = self.client.post(
            "/api/auth/register/",
            {
                "username": "newcompany",
                "password": "securepass123",
                "company_name": "New Company",
                "email": "new@example.com"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 201)
        self.assertIn("api_key", response.data)
        self.assertIn("access", response.data)

    def test_duplicate_registration(self):

        response = self.client.post(
            "/api/auth/register/",
            {
                "username": "testclient",
                "password": "securepass123",
                "company_name": "Duplicate Company",
                "email": "duplicate@example.com"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 400)

    def test_login_success(self):

        response = self.client.post(
            "/api/auth/login/",
            {
                "username": "testclient",
                "password": "testpass123"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)

    def test_invalid_login(self):

        response = self.client.post(
            "/api/auth/login/",
            {
                "username": "testclient",
                "password": "wrongpassword"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 401)

    def test_query_without_token(self):

        response = self.client.post(
            "/api/kb/query/",
            {"search": "Django"},
            format="json"
        )

        self.assertEqual(response.status_code, 401)

    def test_valid_query(self):

        self.authenticate()

        response = self.client.post(
            "/api/kb/query/",
            {"search": "Django"},
            format="json"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)

    def test_empty_query(self):

        self.authenticate()

        response = self.client.post(
            "/api/kb/query/",
            {"search": ""},
            format="json"
        )

        self.assertEqual(response.status_code, 400)

    def test_query_no_results(self):

        self.authenticate()

        response = self.client.post(
            "/api/kb/query/",
            {"search": "unknownxyz123"},
            format="json"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 0)
        self.assertEqual(response.data["results"], [])

        self.assertTrue(
            QueryLog.objects.filter(
                search_term="unknownxyz123",
                results_count=0
            ).exists()
        )

    def test_query_logging(self):

        self.authenticate()

        self.client.post(
            "/api/kb/query/",
            {"search": "Django"},
            format="json"
        )

        self.assertEqual(QueryLog.objects.count(), 1)

    def test_client_cannot_access_admin(self):

        self.authenticate()

        response = self.client.get(
            "/api/admin/usage-summary/"
        )

        self.assertEqual(response.status_code, 403)

    def test_admin_can_access_summary(self):

        self.company.role = Company.Role.ADMIN
        self.company.save()

        self.authenticate()

        response = self.client.get(
            "/api/admin/usage-summary/"
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            "total_queries",
            response.data
        )

        self.assertIn(
            "active_companies",
            response.data
        )

        self.assertIn(
            "top_search_terms",
            response.data
        )