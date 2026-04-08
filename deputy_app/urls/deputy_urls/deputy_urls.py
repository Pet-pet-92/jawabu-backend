from django.urls import path

from deputy_app.views.deputy_views.dashboard_views import deputy_dashboard


urlpatterns = [
    path("dashboard/", deputy_dashboard, name="deputy_dashboard"),
]

