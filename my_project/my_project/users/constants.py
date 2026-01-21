from django.db import models
from django.utils.translation import gettext_lazy as _


class UserRole(models.TextChoices):
    SUPERADMIN = "superadmin", _("Superadmin")
    ADMIN = "admin", _("Admin")
    CREATOR = "creator", _("Creator")


class AccountStatus(models.TextChoices):
    PENDING = "pending", _("Pending")
    ACTIVE = "active", _("Active")
    SUSPENDED = "suspended", _("Suspended")
