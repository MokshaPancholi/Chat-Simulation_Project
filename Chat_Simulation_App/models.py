# Chat_Simulation_App/models.py
"""
Django Models for Secure Chat Application
Handles user authentication for User A and User B
"""

from django.db import models
from django.contrib.auth.models import AbstractUser


class ChatUser(AbstractUser):
    """
    Custom user model for the secure chat application.

    Features:
    - Extends Django's built-in User model
    - Supports two authenticated users (User A and User B)
    - Tracks message counts for encryption key rotation
    """

    # Additional fields beyond Django's default User
    display_name = models.CharField(
        max_length=50,
        help_text="Display name shown in chat interface"
    )

    message_count = models.IntegerField(
        default=0,
        help_text="Total messages sent by this user (for key rotation)"
    )

    last_active = models.DateTimeField(
        auto_now=True,
        help_text="Last time user was active"
    )

    class Meta:
        verbose_name = "Chat User"
        verbose_name_plural = "Chat Users"

    def __str__(self):
        return f"{self.username} ({self.display_name})"

    def increment_message_count(self):
        """Increment message count for key rotation"""
        self.message_count += 1
        self.save(update_fields=['message_count'])

    def get_current_key_index(self):
        """Get current key index based on message count"""
        return self.message_count % 7

# Note: We're using MongoDB for message storage (not Django ORM)
# Messages are stored in MongoDB Atlas with encryption metadata