import json

from django.conf import settings
from django.http import HttpRequest, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import BitrixIdentity, Portal, ReviewSettings


def _is_authorized(request: HttpRequest) -> bool:
    expected_token = settings.STAFF_LK_API_TOKEN
    if not expected_token:
        return False

    auth_header = request.headers.get("Authorization", "")
    prefix = "Bearer "
    if not auth_header.startswith(prefix):
        return False

    return auth_header.removeprefix(prefix).strip() == expected_token


def _disabled_response(
    *,
    member_id: str,
    bitrix_user_id: int | None,
    known_user: bool,
    has_settings: bool = False,
) -> JsonResponse:
    return JsonResponse(
        {
            "service": "reviews",
            "member_id": member_id,
            "bitrix_user_id": bitrix_user_id,
            "known_user": known_user,
            "has_settings": has_settings,
            "enabled": False,
        }
    )


@csrf_exempt
@require_POST
def review_settings(request: HttpRequest) -> JsonResponse:
    if not settings.STAFF_LK_API_TOKEN:
        return JsonResponse({"error": "api_token_not_configured"}, status=503)

    if not _is_authorized(request):
        return JsonResponse({"error": "unauthorized"}, status=401)

    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "invalid_json"}, status=400)

    member_id = str(payload.get("member_id", "")).strip()
    raw_bitrix_user_id = payload.get("bitrix_user_id")
    if not member_id or raw_bitrix_user_id in {None, ""}:
        return JsonResponse(
            {"error": "member_id_and_bitrix_user_id_are_required"},
            status=400,
        )

    try:
        bitrix_user_id = int(raw_bitrix_user_id)
    except (TypeError, ValueError):
        return JsonResponse({"error": "invalid_bitrix_user_id"}, status=400)

    portal = Portal.objects.filter(member_id=member_id).first()
    if portal is None:
        return _disabled_response(
            member_id=member_id,
            bitrix_user_id=bitrix_user_id,
            known_user=False,
        )

    identity = BitrixIdentity.objects.filter(
        portal=portal,
        bitrix_user_id=bitrix_user_id,
    ).first()
    if identity is None:
        return _disabled_response(
            member_id=member_id,
            bitrix_user_id=bitrix_user_id,
            known_user=False,
        )

    review_settings_obj = ReviewSettings.objects.filter(identity=identity).first()
    if review_settings_obj is None:
        return _disabled_response(
            member_id=member_id,
            bitrix_user_id=bitrix_user_id,
            known_user=True,
        )

    return JsonResponse(
        {
            "service": "reviews",
            "member_id": member_id,
            "bitrix_user_id": bitrix_user_id,
            "known_user": True,
            "has_settings": True,
            "enabled": review_settings_obj.enabled,
        }
    )
