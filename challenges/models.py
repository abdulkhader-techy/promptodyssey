from django.db import models
from django.conf import settings

# Create your models here.
class Challenge(models.Model):

    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]

    title = models.CharField(max_length=200)
    difficulty = models.CharField(
        max_length=10,
        choices=DIFFICULTY_CHOICES,
        default='easy'
    )
    scenario = models.TextField()
    goal = models.TextField()
    constraints = models.TextField()
    expected_output = models.TextField(blank=True, null=True)
    expected_output_type = models.CharField(max_length=100)
    xp_reward = models.IntegerField(default=10)
    is_active = models.BooleanField(default=True)
    is_today = models.BooleanField(default=False)
    daily_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        if self.is_today:
            # If turning ON, set the date
            if not self.daily_date:
                 from django.utils.timezone import now
                 self.daily_date = now().date()
            
            # Ensure no other challenge is today (failsafe)
            Challenge.objects.filter(is_today=True).exclude(pk=self.pk).update(is_today=False)
        else:
            # If turning OFF, clear the date? Or keep history?
            # Keeping history is better for "Past Daily Challenges", but for now let's just keep simple logic.
            pass
            
        super().save(*args, **kwargs)


