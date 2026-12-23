from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count
from django.utils.timezone import now
from datetime import timedelta
from challenges.models import Challenge
from submissions.models import Submission


from django.utils.timezone import now
from datetime import timedelta
from challenges.models import Challenge
from submissions.models import Submission


@login_required
def leaderboard_view(request):
    from challenges.utils import refresh_daily_challenges
    refresh_daily_challenges() # Check expiry before loading logic
    timeframe = request.GET.get("timeframe", "all_time")
    
    # Base query for VALID submissions
    base_queryset = Submission.objects.filter(
        is_deleted=False,
        status__in=["approved", "submitted"]
    )

    leaderboard = []
    period_label = "Global Rankings"

    if timeframe == "daily":
        period_label = "Today's Top 3"
        # 1. Find today's challenge
        #    (If there are multiple active today, pick the first one or filter narrowly)
        today_challenge = Challenge.objects.filter(is_today=True).first()

        if today_challenge:
            # 2. Filter submissions for *that* challenge created *today*
            #    Note: 'created_at__date' checks the date part.
            leaderboard = (
                base_queryset
                .filter(
                    challenge=today_challenge,
                    created_at__date=now().date()
                )
                .values("user__id", "user__username")
                .annotate(
                    avg_score=Avg("score"),
                    submissions_count=Count("id")
                )
                .filter(submissions_count__gte=1)
                .order_by("-avg_score", "-submissions_count")
            )
            # Daily requires only top 3
            # We can slice in the template or here. 
            # The user said "daily should display three winners". 
            # We'll pass the queryset, template slices it anyway for the podium.
            
    elif timeframe == "weekly":
        period_label = "Weekly Champions"
        # Weekly: reset every Monday.
        # Find the most recent Monday.
        today = now().date()
        # weekday(): Monday is 0, Sunday is 6
        # Subtract current weekday from today to get Monday
        monday = today - timedelta(days=today.weekday())
        
        leaderboard = (
            base_queryset
            .filter(created_at__date__gte=monday)
            .values("user__id", "user__username")
            .annotate(
                avg_score=Avg("score"),
                submissions_count=Count("id")
            )
            .filter(submissions_count__gte=1)
            .order_by("-avg_score", "-submissions_count")
        )

    else: # all_time
        period_label = "All-Time Legends"
        leaderboard = (
            base_queryset
            .values("user__id", "user__username")
            .annotate(
                avg_score=Avg("score"),
                submissions_count=Count("id")
            )
            .filter(submissions_count__gte=1)
            .order_by("-avg_score", "-submissions_count")
        )

    return render(
        request,
        "leaderboard/leaderboard.html",
        {
            "leaderboard": leaderboard,
            "period_label": period_label,
            "current_timeframe": timeframe
        }
    )

def daily_leaderboard(request):
    from challenges.utils import refresh_daily_challenges
    refresh_daily_challenges()
    today_challenge = Challenge.objects.filter(is_today=True).first()

    submissions = []
    if today_challenge:
        submissions = (
            Submission.objects
            .filter(
                challenge=today_challenge,
                created_at__date=now().date(),
                status="approved"  # IMPORTANT
            )
            .select_related("user")
            .order_by("-score", "created_at")
        )

    return render(request, "leaderboard/daily.html", {
        "challenge": today_challenge,
        "submissions": submissions
    })