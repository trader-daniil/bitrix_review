from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .forms import EmployeeSettingsForm
from .models import BitrixIdentity, EmployeeSettings, Service
from .services.bitrix import BitrixAuthError, BitrixClient, BitrixLaunch, BitrixProfile, extract_launch
from .services.identity import get_identity_for_user, record_settings_update, sync_identity


def home(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("portal:service_catalog")
    return redirect("portal:bitrix_launch")


@csrf_exempt
@require_http_methods(["GET", "POST"])
def bitrix_launch(request: HttpRequest) -> HttpResponse:
    try:
        if request.method == "POST" and request.POST:
            launch_data = request.GET.copy()
            launch_data.update(request.POST)
            launch = extract_launch(launch_data)
            profile = BitrixClient(launch).profile()
        elif settings.ALLOW_DEV_LOGIN:
            launch = BitrixLaunch(
                auth_id="dev",
                refresh_id="",
                domain="dev.local",
                member_id="dev",
            )
            profile = BitrixProfile(
                bitrix_user_id=1,
                login="dev",
                first_name="Local",
                last_name="Developer",
                email="dev@example.local",
            )
        else:
            raise BitrixAuthError("Bitrix launch POST payload is required")
    except BitrixAuthError as exc:
        return render(
            request,
            "portal/launch_error.html",
            {"error": str(exc), "allow_dev_login": settings.ALLOW_DEV_LOGIN},
            status=400,
        )

    identity = sync_identity(launch, profile)
    login(request, identity.user, backend="django.contrib.auth.backends.ModelBackend")
    return redirect("portal:service_catalog")


@login_required
def service_catalog(request: HttpRequest) -> HttpResponse:
    identity = get_object_or_404(
        BitrixIdentity.objects.select_related("portal", "user"),
        user=request.user,
    )
    services = Service.objects.filter(is_active=True)
    return render(
        request,
        "portal/service_catalog.html",
        {"identity": identity, "services": services},
    )


@login_required
def service_detail(request: HttpRequest, code: str) -> HttpResponse:
    identity = get_object_or_404(
        BitrixIdentity.objects.select_related("portal", "user"),
        user=request.user,
    )
    service = get_object_or_404(Service, code=code, is_active=True)
    return render(
        request,
        "portal/service_detail.html",
        {"identity": identity, "service": service},
    )


@login_required
@require_http_methods(["GET", "POST"])
def settings_view(request: HttpRequest) -> HttpResponse:
    identity = get_object_or_404(
        BitrixIdentity.objects.select_related("portal", "user"),
        user=request.user,
    )
    employee_settings, _ = EmployeeSettings.objects.get_or_create(identity=identity)

    if request.method == "POST":
        form = EmployeeSettingsForm(request.POST, instance=employee_settings)
        if form.is_valid():
            saved = form.save()
            record_settings_update(
                actor=identity,
                target=identity,
                payload={
                    "test_checkbox": saved.test_checkbox,
                    "display_name": saved.display_name,
                },
            )
            messages.success(request, "Настройки сохранены.")
            return redirect("portal:settings")
    else:
        form = EmployeeSettingsForm(instance=employee_settings)

    return render(
        request,
        "portal/settings.html",
        {"identity": identity, "form": form},
    )


def is_app_admin(user) -> bool:
    return user.is_authenticated and user.is_staff


@user_passes_test(is_app_admin)
def admin_settings(request: HttpRequest) -> HttpResponse:
    identity = get_identity_for_user(request.user)
    settings_list = (
        EmployeeSettings.objects.select_related("identity", "identity__portal")
        .order_by("identity__portal__domain", "identity__bitrix_user_id")
    )
    return render(
        request,
        "portal/admin_settings.html",
        {"identity": identity, "settings_list": settings_list},
    )
