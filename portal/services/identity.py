from django.contrib.auth import get_user_model
from django.db import transaction

from portal.models import AuditLog, BitrixIdentity, EmployeeSettings, Portal
from portal.services.bitrix import BitrixLaunch, BitrixProfile


def username_for(member_id: str, bitrix_user_id: int) -> str:
    return f"b24:{member_id}:{bitrix_user_id}"[:150]


@transaction.atomic
def sync_identity(launch: BitrixLaunch, profile: BitrixProfile) -> BitrixIdentity:
    portal, _ = Portal.objects.update_or_create(
        member_id=launch.member_id,
        defaults={"domain": launch.domain},
    )

    username = username_for(launch.member_id, profile.bitrix_user_id)
    User = get_user_model()
    user, user_created = User.objects.get_or_create(
        username=username,
        defaults={
            "email": profile.email,
            "first_name": profile.first_name,
            "last_name": profile.last_name,
        },
    )
    changed = False
    for field, value in {
        "email": profile.email,
        "first_name": profile.first_name,
        "last_name": profile.last_name,
    }.items():
        if getattr(user, field) != value:
            setattr(user, field, value)
            changed = True
    if user_created:
        user.set_unusable_password()
        changed = True
    if changed:
        user.save()

    identity, _ = BitrixIdentity.objects.update_or_create(
        portal=portal,
        bitrix_user_id=profile.bitrix_user_id,
        defaults={
            "user": user,
            "bitrix_login": profile.login,
            "first_name": profile.first_name,
            "last_name": profile.last_name,
            "email": profile.email,
        },
    )
    EmployeeSettings.objects.get_or_create(identity=identity)
    return identity


def get_identity_for_user(user) -> BitrixIdentity | None:
    if not user.is_authenticated:
        return None
    return BitrixIdentity.objects.select_related("portal", "user").filter(user=user).first()


def record_settings_update(actor: BitrixIdentity, target: BitrixIdentity, payload: dict) -> None:
    AuditLog.objects.create(
        actor=actor,
        target_identity=target,
        action="settings.update",
        payload=payload,
    )

