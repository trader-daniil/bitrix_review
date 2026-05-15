import json

from django.test import TestCase, override_settings
from django.urls import reverse

from portal.models import AuditLog, BitrixIdentity, EmployeeSettings, ReviewSettings, Service


class DevLaunchTests(TestCase):
    @override_settings(ALLOW_DEV_LOGIN=True)
    def test_dev_launch_creates_identity_and_session(self):
        response = self.client.get(reverse("portal:bitrix_launch"))

        self.assertRedirects(response, reverse("portal:service_catalog"))
        self.assertEqual(BitrixIdentity.objects.count(), 1)
        identity = BitrixIdentity.objects.get()
        self.assertEqual(identity.portal.member_id, "dev")
        self.assertEqual(identity.bitrix_user_id, 1)
        self.assertTrue(EmployeeSettings.objects.filter(identity=identity).exists())


class ServiceCatalogTests(TestCase):
    @override_settings(ALLOW_DEV_LOGIN=True)
    def test_user_sees_active_services_after_launch(self):
        self.client.get(reverse("portal:bitrix_launch"))

        response = self.client.get(reverse("portal:service_catalog"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Отзывы")
        self.assertContains(response, "Визитки")

    @override_settings(ALLOW_DEV_LOGIN=True)
    def test_inactive_service_is_hidden(self):
        Service.objects.filter(code="business-cards").update(is_active=False)
        self.client.get(reverse("portal:bitrix_launch"))

        response = self.client.get(reverse("portal:service_catalog"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Отзывы")
        self.assertNotContains(response, "Визитки")

    @override_settings(ALLOW_DEV_LOGIN=True)
    def test_user_can_open_service_page(self):
        self.client.get(reverse("portal:bitrix_launch"))

        response = self.client.get(reverse("portal:service_detail", args=["reviews"]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Отзывы")


class SettingsTests(TestCase):
    @override_settings(ALLOW_DEV_LOGIN=True)
    def test_user_can_save_settings(self):
        self.client.get(reverse("portal:bitrix_launch"))

        response = self.client.post(
            reverse("portal:settings"),
            {"test_checkbox": "on", "display_name": "Daniil"},
        )

        self.assertRedirects(response, reverse("portal:settings"))
        settings = EmployeeSettings.objects.get()
        self.assertTrue(settings.test_checkbox)
        self.assertEqual(settings.display_name, "Daniil")
        self.assertEqual(AuditLog.objects.count(), 1)

    @override_settings(ALLOW_DEV_LOGIN=True)
    def test_non_staff_user_cannot_open_app_admin(self):
        self.client.get(reverse("portal:bitrix_launch"))

        response = self.client.get(reverse("portal:admin_settings"))

        self.assertEqual(response.status_code, 302)


class ReviewsApiTests(TestCase):
    def post_review_settings(self, payload, token="test-token"):
        return self.client.post(
            reverse("portal:api_review_settings"),
            data=json.dumps(payload),
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {token}",
        )

    @override_settings(STAFF_LK_API_TOKEN="test-token")
    def test_requires_bearer_token(self):
        response = self.client.post(
            reverse("portal:api_review_settings"),
            data=json.dumps({"member_id": "dev", "bitrix_user_id": 1}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["error"], "unauthorized")

    @override_settings(STAFF_LK_API_TOKEN="test-token")
    def test_unknown_user_returns_disabled_settings(self):
        response = self.post_review_settings(
            {"member_id": "unknown", "bitrix_user_id": 999}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "service": "reviews",
                "member_id": "unknown",
                "bitrix_user_id": 999,
                "known_user": False,
                "has_settings": False,
                "enabled": False,
            },
        )

    @override_settings(ALLOW_DEV_LOGIN=True, STAFF_LK_API_TOKEN="test-token")
    def test_known_user_without_review_settings_returns_disabled_settings(self):
        self.client.get(reverse("portal:bitrix_launch"))

        response = self.post_review_settings({"member_id": "dev", "bitrix_user_id": 1})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "service": "reviews",
                "member_id": "dev",
                "bitrix_user_id": 1,
                "known_user": True,
                "has_settings": False,
                "enabled": False,
            },
        )

    @override_settings(ALLOW_DEV_LOGIN=True, STAFF_LK_API_TOKEN="test-token")
    def test_known_user_with_review_settings_returns_saved_value(self):
        self.client.get(reverse("portal:bitrix_launch"))
        identity = BitrixIdentity.objects.get()
        ReviewSettings.objects.create(identity=identity, enabled=True)

        response = self.post_review_settings({"member_id": "dev", "bitrix_user_id": 1})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "service": "reviews",
                "member_id": "dev",
                "bitrix_user_id": 1,
                "known_user": True,
                "has_settings": True,
                "enabled": True,
            },
        )
