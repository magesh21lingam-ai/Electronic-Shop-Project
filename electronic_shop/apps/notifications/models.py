from django.db import models


class Notification(models.Model):

    message = models.TextField()

    phone = models.CharField(max_length=20, blank=True, null=True)

    status = models.CharField(
        max_length=50,
        default="pending"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.status} - {self.created_at}"