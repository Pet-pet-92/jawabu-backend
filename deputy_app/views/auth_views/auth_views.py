import logging

from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from ...models import User, UserSession
from deputy_app.serializers.auth_serializers.auth_serializers import (
    UserLoginSerializer,
    UserRegistrationSerializer,
    UserSerializer,
    UserSessionSerializer,
)

logger = logging.getLogger(__name__)


def get_tokens_for_user(user: User):
    refresh = RefreshToken.for_user(user)
    refresh["role"] = user.role or None
    refresh["email"] = user.email
    refresh["is_staff"] = user.is_staff
    refresh["is_superuser"] = user.is_superuser
    return {"refresh": str(refresh), "access": str(refresh.access_token)}


def create_user_session(user: User, request, tokens):
    session = UserSession.objects.create(
        user=user,
        access_token=tokens["access"],
        refresh_token=tokens["refresh"],
        client_ip=request.META.get("REMOTE_ADDR"),
        user_agent=request.META.get("HTTP_USER_AGENT", ""),
        expires_at=timezone.now() + timezone.timedelta(days=7),
    )
    return session


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def register(request):
    serializer = UserRegistrationSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    try:
        user = serializer.save()
        tokens = get_tokens_for_user(user)
        session = create_user_session(user, request, tokens)
        user_data = UserSerializer(user).data
        return Response(
            {
                "message": "User registered successfully",
                "user": user_data,
                "access": tokens["access"],
                "refresh": tokens["refresh"],
                "session_id": str(session.id),
            },
            status=status.HTTP_201_CREATED,
        )
    except Exception as e:
        logger.exception("Registration error")
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def login(request):
    serializer = UserLoginSerializer(data=request.data, context={"request": request})
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_401_UNAUTHORIZED)

    user = serializer.validated_data["user"]
    tokens = get_tokens_for_user(user)
    session = create_user_session(user, request, tokens)
    user_data = UserSerializer(user).data

    return Response(
        {
            "message": "Login successful",
            "user": user_data,
            "access": tokens["access"],
            "refresh": tokens["refresh"],
            "session_id": str(session.id),
        },
        status=status.HTTP_200_OK,
    )


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def logout(request):
    try:
        refresh_token_value = request.data.get("refresh_token")
        if refresh_token_value:
            try:
                token = RefreshToken(refresh_token_value)
                token.blacklist()
            except Exception:
                pass

        UserSession.objects.filter(user=request.user, revoked=False).update(revoked=True)
        return Response({"message": "Logout successful"}, status=status.HTTP_200_OK)
    except Exception as e:
        logger.exception("Logout error")
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def refresh_token(request):
    refresh_token_value = request.data.get("refresh_token")
    if not refresh_token_value:
        return Response({"error": "Refresh token is required"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        token = RefreshToken(refresh_token_value)
        user_id = token.payload.get("user_id")
        user = User.objects.get(id=user_id)

        new_tokens = get_tokens_for_user(user)

        session = UserSession.objects.filter(
            user=user, refresh_token=refresh_token_value, revoked=False
        ).first()
        if session:
            session.access_token = new_tokens["access"]
            session.refresh_token = new_tokens["refresh"]
            session.save(update_fields=["access_token", "refresh_token", "last_activity"])

        return Response(
            {"access": new_tokens["access"], "refresh": new_tokens["refresh"]},
            status=status.HTTP_200_OK,
        )
    except Exception:
        return Response({"error": "Invalid refresh token"}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def validate_token(request):
    user_data = UserSerializer(request.user).data
    return Response({"valid": True, "user": user_data}, status=status.HTTP_200_OK)


@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def get_active_sessions(request):
    sessions = (
        UserSession.objects.filter(
            user=request.user, revoked=False, expires_at__gt=timezone.now()
        )
        .order_by("-last_activity")
    )
    serializer = UserSessionSerializer(sessions, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def revoke_session(request, session_id):
    try:
        session = UserSession.objects.get(id=session_id, user=request.user)
        session.revoked = True
        session.save(update_fields=["revoked", "last_activity"])
        return Response({"message": "Session revoked successfully"}, status=status.HTTP_200_OK)
    except UserSession.DoesNotExist:
        return Response({"error": "Session not found"}, status=status.HTTP_404_NOT_FOUND)

