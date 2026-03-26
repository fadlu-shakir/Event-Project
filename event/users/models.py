from django.contrib.auth.models import AbstractUser
from django.db import models
from random import randint

class CustomUser(AbstractUser):
    username = models.CharField(max_length=100, unique=True)  # ❗ removed comma
    email = models.EmailField(unique=True)
    otp = models.CharField(max_length=6, blank=True, null=True)

    def generate_otp(self):
        otp_number = f"{randint(1000, 9999)}{self.id or ''}"
        self.otp = otp_number
        self.save()
        return otp_number