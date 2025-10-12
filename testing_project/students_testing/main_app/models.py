from django.db import models
from django.contrib.auth.models import User

class AdminProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='admin_profile')
    admin_level = models.CharField(max_length=50, choices=[('superadmin', 'Superadmin'), ('admin', 'Admin'), ('moderator', 'Moderator')])
    is_active = models.BooleanField(default=True)
    permissions = models.JSONField(default=dict)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    

    def __str__(self):
        return f"{self.user.username} - {self.admin_level}"