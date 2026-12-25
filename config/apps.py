from django.contrib.admin.apps import AdminConfig
from django.contrib.auth.apps import AuthConfig
from django.contrib.contenttypes.apps import ContentTypesConfig


class SQLAdminConfig(AdminConfig):
    default_auto_field = "django.db.models.BigAutoField"


class SQLAuthConfig(AuthConfig):
    default_auto_field = "django.db.models.BigAutoField"


class SQLContentTypesConfig(ContentTypesConfig):
    default_auto_field = "django.db.models.BigAutoField"
