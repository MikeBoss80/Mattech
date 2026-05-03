"""
API URL Configuration
Main router for MatTech API
"""

from django.urls import path, include

app_name = "api"

urlpatterns = [

    # Core API
    path("v1/", include(("apps.api.urls", "api_v1"), namespace="v1")),

]