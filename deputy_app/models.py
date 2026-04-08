import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    ROLE_CHOICES = [
        ("teacher", "Teacher"),
        ("accountant", "Accountant"),
        ("registrar", "Registrar"),
        ("bursar", "Bursar"),
        ("hr_manager", "HR Manager"),
        ("system_admin", "System Admin"),
        ("principal", "Principal"),
        ("deputy_principal", "Deputy Principal"),
        ("director_studies", "Director of Studies"),
        ("student", "Student"),
    ]

    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    role = models.CharField(max_length=50, choices=ROLE_CHOICES, blank=True, null=True)

    user_code = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    failed_attempts = models.PositiveIntegerField(default=0)
    locked_until = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return self.username or self.email


class UserSession(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sessions")

    access_token = models.TextField()
    refresh_token = models.TextField()

    login_time = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField()

    client_ip = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True)

    revoked = models.BooleanField(default=False)

    class Meta:
        indexes = [
            models.Index(fields=["user", "revoked"]),
            models.Index(fields=["expires_at"]),
        ]

    def is_active(self):
        return (not self.revoked) and (self.expires_at > timezone.now())

