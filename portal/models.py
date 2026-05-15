from django.conf import settings
from django.db import models


class Portal(models.Model):
    member_id = models.CharField(max_length=128, unique=True)
    domain = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    last_seen_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["domain"]

    def __str__(self) -> str:
        return f"{self.domain} ({self.member_id})"


class BitrixIdentity(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    portal = models.ForeignKey(Portal, on_delete=models.CASCADE)
    bitrix_user_id = models.PositiveBigIntegerField()
    bitrix_login = models.CharField(max_length=255, blank=True)
    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)
    email = models.EmailField(blank=True)
    last_seen_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["portal", "bitrix_user_id"],
                name="unique_bitrix_user_per_portal",
            )
        ]
        ordering = ["portal__domain", "bitrix_user_id"]

    def __str__(self) -> str:
        return f"{self.portal.domain}: {self.display_name}"

    @property
    def display_name(self) -> str:
        full_name = f"{self.first_name} {self.last_name}".strip()
        return full_name or self.email or self.bitrix_login or str(self.bitrix_user_id)


class EmployeeSettings(models.Model):
    identity = models.OneToOneField(BitrixIdentity, on_delete=models.CASCADE)
    test_checkbox = models.BooleanField(default=False)
    display_name = models.CharField(max_length=150, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "employee settings"
        verbose_name_plural = "employee settings"

    def __str__(self) -> str:
        return f"Settings for {self.identity.display_name}"


class Service(models.Model):
    code = models.SlugField(max_length=64, unique=True)
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_order", "name"]

    def __str__(self) -> str:
        return self.name


class ReviewSettings(models.Model):
    identity = models.OneToOneField(BitrixIdentity, on_delete=models.CASCADE)
    enabled = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "review settings"
        verbose_name_plural = "review settings"

    def __str__(self) -> str:
        return f"Review settings for {self.identity.display_name}"


class AuditLog(models.Model):
    actor = models.ForeignKey(
        BitrixIdentity,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_actions",
    )
    target_identity = models.ForeignKey(
        BitrixIdentity,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_events",
    )
    action = models.CharField(max_length=64)
    payload = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.action} at {self.created_at:%Y-%m-%d %H:%M:%S}"
