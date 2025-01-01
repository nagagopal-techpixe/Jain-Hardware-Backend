from django.db import models
from django.contrib.auth.models import AbstractBaseUser
from django.utils.translation import gettext_lazy as _
from auth_app.managers import UserManager
# from order_app.models import Cart

# Create your models here.

class AbstractTime(models.Model):
    """ For Every Database Table """
    created_at = models.DateTimeField("Created Date", auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True



class User(AbstractBaseUser):
    """User model."""
    user_type_choices = (
        ('RU', 'Regular User'),
        ('PU', 'Premium User'),
        ('SU', 'Super Admin User')
    )
    name = models.CharField(max_length=255, null=True, blank=True)
    email = models.EmailField(verbose_name="email address", max_length=255, unique=True)
    user_type = models.CharField("User Type", choices=user_type_choices, max_length=250, default='RU')
    is_active = models.BooleanField("Is Active*", default=True)
    is_admin = models.BooleanField("Is Admin", default=False)
    phone = models.CharField(max_length=255, default='', null=True, blank=True)

    objects = UserManager()

    USERNAME_FIELD = "email"

    def __str__(self):
        return self.email

    def has_perm(self, perm, obj=None):
        """Does the user have a specific permission?"""
        # Simplest possible answer: Yes, always
        return True

    def has_module_perms(self, app_label):
        """Does the user have permissions to view the app `app_label`?"""

        # Simplest possible answer: Yes, always
        return True

    @property
    def is_staff(self):
        """Is the user a member of staff?"""
        # Simplest possible answer: All admins are staff
        return self.is_admin
    
class Address(AbstractTime):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    email = models.CharField(max_length=255, default='')
    phone = models.CharField(max_length=255, default='')
    address = models.CharField(max_length=255, null=False, blank=False)
    city = models.CharField(max_length=255, null=False, blank=False)
    state = models.CharField(max_length=255, null=False, blank=False)
    country = models.CharField(max_length=255, null=False, blank=False)
    zip_code = models.CharField(max_length=255, null=False, blank=False)

    