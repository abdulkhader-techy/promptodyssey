from django.db import models
from django.contrib.auth.models import User
from challenges.models import Challenge

class Submission(models.Model):
    STATUS_CHOICES = [
        ("approved", "Approved"),
        ("hidden", "Hidden"),
        ("flagged", "Flagged"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    challenge = models.ForeignKey(Challenge, on_delete=models.CASCADE)

    prompt_text = models.TextField()
    score = models.IntegerField(default=0)
    feedback = models.TextField(blank=True)
    evaluation_data = models.JSONField(blank=True, null=True)


    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default="approved"
    )

    is_deleted = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def award_xp(self):
        base_xp = self.challenge.xp_reward
        if self.challenge.is_today:
            return base_xp + 15
        return base_xp

    def __str__(self):
        return f"{self.user} → {self.challenge} ({self.score})"

