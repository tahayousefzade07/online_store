from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.exceptions import ValidationError


class User(AbstractUser):

    class Role(models.TextChoices):
        CUSTOMER = "customer", "Customer"
        SELLER = "seller", "Seller"

    email = models.EmailField(unique=True, blank=True, null=True)
    username = models.CharField(max_length=32, unique=True, blank=True, null=True)
    
    def clean(self):
        super().clean()

        if not self.username and not self.email:
            raise ValidationError(
                'You must provide either username or email.'
            )

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.CUSTOMER)

    def __str__(self):
        return self.username or self.email or f"User {self.pk}"