from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Avg
from django.http import Http404
from .models import Submission
import json
from django.utils.timezone import now


@login_required
def submission_result(request, submission_id):
    """
    Shows a single submission result to the user.
    Hidden or deleted submissions are NOT accessible.
    """

    submission = get_object_or_404(
        Submission,
        id=submission_id,
        user=request.user,
        is_deleted=False
    )

    # Prevent viewing hidden submissions
    if submission.status == "hidden":
        raise Http404("Submission not available")

    data = submission.evaluation_data or {}

    if isinstance(data, str):
        try:
            data = json.loads(data)
        except json.JSONDecodeError:
            data = {}

    # Build criteria results
    criteria_results = [
        {
            "name": key.replace("_", " ").title(),
            "score": score,
            "percentage": score * 10
        }
        for key, score in data.get("criteria_scores", {}).items()
    ]

    strengths = data.get("strengths", [])
    improvements = data.get("improvements", [])

    return render(
        request,
        "submissions/submission_result.html",
        {
            "submission": submission,
            "challenge": submission.challenge,
            "criteria_results": criteria_results,
            "strengths": strengths,
            "improvements": improvements,
        }
    )


@login_required
def submission_list(request):
    """
    Lists all visible submissions for the logged-in user.
    Hidden and deleted submissions are excluded.
    """

    submissions = (
        Submission.objects
        .filter(
            user=request.user,
            is_deleted=False
        )
        .exclude(status="hidden")
        .select_related("challenge")
        .order_by("-created_at")
    )

    avg_score = submissions.aggregate(avg=Avg("score"))["avg"] or 0
    avg_score = round(avg_score, 1)

    return render(
        request,
        "submissions/submission_list.html",
        {
            "submissions": submissions,
            "avg_score": avg_score,
        }
    )
