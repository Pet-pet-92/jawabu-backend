from django.urls import include, path


urlpatterns = [
    path("auth/", include("deputy_app.urls.auth_urls.auth_urls")),
    path("deputy/", include("deputy_app.urls.deputy_urls.deputy_urls")),
]

