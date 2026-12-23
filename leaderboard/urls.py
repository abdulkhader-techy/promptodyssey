from django.urls import path
from .views import leaderboard_view,daily_leaderboard

urlpatterns = [
    path("leaderboard/", leaderboard_view, name="leaderboard"),
    path("daily/", daily_leaderboard, name="daily_leaderboard"),
]
