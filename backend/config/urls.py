from django.contrib import admin
from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token
from .health import health

urlpatterns = [path("admin/", admin.site.urls), path("health/", health), path("api/auth/token/", obtain_auth_token), path("api/", include("content.urls"))]
