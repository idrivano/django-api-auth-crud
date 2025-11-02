from django.db import models
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.models import AbstractUser, Group, Permission

from accounts.manager import UserManager


AUTH_PROVIDER = {'email': 'email', 'google': 'google'}

class User(AbstractUser):
    groups = models.ManyToManyField(
        Group,
        verbose_name=_('groups'),
        blank=True,
        related_name='services_user_groups'
    )
    user_permissions = models.ManyToManyField(
        Permission,
        verbose_name=_('user permissions'),
        blank=True,
        related_name='services_user_permissions'
    )

    is_verified = models.BooleanField(default=False)
    email = models.EmailField(unique=True, db_index=True)
    first_name = models.CharField(max_length=150, null=True)
    last_name = models.CharField(max_length=150, null=True)
    phone_number = models.CharField(max_length=24, null=True, db_index=True)
    profile = models.FileField(upload_to="profile/", blank=True)
    origin = models.CharField(max_length=255, null=True, default='owner')
    platform = models.CharField(max_length=100, null=True, default='django_api')
    register_mode = models.CharField(max_length=100, null=True, default='register')
    auth_provider = models.CharField(max_length=100, null=True, default=AUTH_PROVIDER.get('email'))

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
    objects = UserManager()

    class Meta:
        verbose_name = _("User")
        verbose_name_plural = _("Users")

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"
 