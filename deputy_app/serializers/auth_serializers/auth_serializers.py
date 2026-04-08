from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from rest_framework import serializers

from ...models import User, UserSession


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True)
    phone = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = User
        fields = ("username", "email", "password", "password2", "first_name", "last_name", "phone", "role")
        extra_kwargs = {
            "first_name": {"required": True},
            "last_name": {"required": True},
        }

    def validate(self, attrs):
        if attrs["password"] != attrs["password2"]:
            raise serializers.ValidationError({"password": "Password fields didn't match."})

        if User.objects.filter(email__iexact=attrs["email"]).exists():
            raise serializers.ValidationError({"email": "User with this email already exists."})

        if User.objects.filter(username=attrs["username"]).exists():
            raise serializers.ValidationError({"username": "This username is already taken."})

        return attrs

    def create(self, validated_data):
        validated_data.pop("password2")
        role = validated_data.get("role") or "deputy_principal"

        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
            first_name=validated_data["first_name"],
            last_name=validated_data["last_name"],
            phone=validated_data.get("phone", ""),
            role=role,
        )
        return user


class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True, write_only=True)

    def validate(self, attrs):
        email = attrs.get("email")
        password = attrs.get("password")

        if not (email and password):
            raise serializers.ValidationError("Both email and password are required")

        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            raise serializers.ValidationError("Invalid email or password")

        if user.locked_until and user.locked_until > timezone.now():
            local_locked_time = timezone.localtime(user.locked_until)
            formatted_time = local_locked_time.strftime("%Y-%m-%d %I:%M:%S %p")
            raise serializers.ValidationError(f"Account is locked. Try again after {formatted_time}")

        if not user.is_active:
            raise serializers.ValidationError("Account is inactive. Please contact administrator.")

        if not user.check_password(password):
            user.failed_attempts += 1
            if user.failed_attempts >= 5:
                user.locked_until = timezone.now() + timezone.timedelta(minutes=30)
            user.save(update_fields=["failed_attempts", "locked_until"])
            raise serializers.ValidationError("Invalid email or password")

        if user.failed_attempts > 0:
            user.failed_attempts = 0
            user.locked_until = None
            user.save(update_fields=["failed_attempts", "locked_until"])

        user.last_login = timezone.now()
        user.save(update_fields=["last_login"])

        attrs["user"] = user
        return attrs


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "phone",
            "role",
            "is_active",
            "is_staff",
            "is_superuser",
            "user_code",
        )
        read_only_fields = ("id", "user_code", "is_staff", "is_superuser")

    def get_full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}".strip()


class UserSessionSerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = UserSession
        fields = (
            "id",
            "user",
            "user_username",
            "access_token",
            "refresh_token",
            "login_time",
            "last_activity",
            "expires_at",
            "client_ip",
            "user_agent",
            "revoked",
        )
        read_only_fields = ("id", "login_time", "last_activity", "user_username")

