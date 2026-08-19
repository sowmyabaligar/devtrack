from django.urls import path

from .views import issues, reporters

urlpatterns = [
    path("reporters/", reporters, name="reporters"),
    path("issues/", issues, name="issues"),
]
