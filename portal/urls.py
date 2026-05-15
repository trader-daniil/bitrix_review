from django.urls import path

from . import api, views


app_name = "portal"

urlpatterns = [
    path("", views.home, name="home"),
    path("bitrix/app/", views.bitrix_launch, name="bitrix_launch"),
    path("services/", views.service_catalog, name="service_catalog"),
    path("services/<slug:code>/", views.service_detail, name="service_detail"),
    path("api/reviews/settings/", api.review_settings, name="api_review_settings"),
    path("settings/", views.settings_view, name="settings"),
    path("app-admin/settings/", views.admin_settings, name="admin_settings"),
]
