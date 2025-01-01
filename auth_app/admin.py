from django.contrib import admin
from auth_app.models import User, Address
from django.contrib.auth.models import Group

# Register your models here.
@admin.register(User)
class ArticleAdmin(admin.ModelAdmin):
    readonly_fields=(['password', "is_admin"])
    list_display = ("email", "password", "is_active", "is_admin", "user_type")


admin.site.unregister(Group)
admin.site.register(Address)
