from django.urls import path

from deputy_app.views.auth_views.auth_views import (
    get_active_sessions,
    login,
    logout,
    refresh_token,
    register,
    revoke_session,
    validate_token,
)


urlpatterns = [
    path("register/", register, name="register"),
    path("login/", login, name="login"),
    path("logout/", logout, name="logout"),
    path("refresh-token/", refresh_token, name="refresh_token"),
    path("validate-token/", validate_token, name="validate_token"),
    path("sessions/", get_active_sessions, name="get_sessions"),
    path("sessions/<uuid:session_id>/revoke/", revoke_session, name="revoke_session"),
]

