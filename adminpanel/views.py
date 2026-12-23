from django.contrib.auth.models import User
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db.models import Avg, Count, Q
from django.contrib.auth.decorators import login_required

from challenges.models import Challenge
from submissions.models import Submission
from .decorators import admin_required
from .forms import AdminChallengeForm


@admin_required
def admin_dashboard(request):
    context = {
        "total_users": User.objects.filter(is_staff=False).count(),
        "total_challenges": Challenge.objects.count(),
        "active_challenges": Challenge.objects.filter(is_active=True).count(),
        "total_submissions": Submission.objects.filter(is_deleted=False).count(),
        "recent_submissions": (
            Submission.objects
            .filter(is_deleted=False)
            .select_related("user", "challenge")
            .order_by("-created_at")[:4]
        )
    }

    return render(request, "adminpanel/dashboard.html", context)


@admin_required
def admin_challenge_list(request):
    challenges = Challenge.objects.all().order_by("difficulty", "-created_at")
    return render(request, "adminpanel/challenges/challenge_list.html", {
        "challenges": challenges
    })


@admin_required
@require_POST
def toggle_challenge_status(request, challenge_id):
    challenge = get_object_or_404(Challenge, id=challenge_id)
    challenge.is_active = not challenge.is_active
    challenge.save()

    return JsonResponse({
        "success": True,
        "is_active": challenge.is_active
    })

@admin_required
def admin_challenge_create(request):
    form = AdminChallengeForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Challenge created successfully.")
        return redirect("admin_challenge_list")

    return render(request, "adminpanel/challenges/challenge_form.html", {
        "form": form,
        "mode": "create"
    })



@admin_required
def admin_challenge_edit(request, challenge_id):
    challenge = get_object_or_404(Challenge, id=challenge_id)
    form = AdminChallengeForm(request.POST or None, instance=challenge)

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Challenge updated successfully.")
        return redirect("admin_challenge_list")

    return render(request, "adminpanel/challenges/challenge_form.html", {
        "form": form,
        "mode": "edit",
        "challenge": challenge
    })


@admin_required
def delete_challenge(request, challenge_id):
    challenge = get_object_or_404(Challenge, id=challenge_id)
    challenge.delete()
    messages.success(request, "Challenge deleted.")
    return redirect("admin_challenge_list")


@admin_required
def admin_submission_list(request):
    submissions = (
        Submission.objects
        .filter(is_deleted=False)
        .select_related("user", "challenge")
        .order_by("-created_at")
    )

    # Search
    query = request.GET.get("q")
    if query:
        submissions = submissions.filter(
            Q(user__username__icontains=query) |
            Q(challenge__title__icontains=query)
        )

    # Difficulty filter
    difficulty = request.GET.get("difficulty")
    if difficulty:
        submissions = submissions.filter(
            challenge__difficulty__iexact=difficulty
        )

    return render(
        request,
        "adminpanel/submissions/submission_list.html",
        {"submissions": submissions}
    )



@admin_required
def admin_submission_detail(request, pk):
    submission = get_object_or_404(Submission, pk=pk)

    evaluation = submission.evaluation_data or {}

    criteria_results = [
        {
            "name": key.replace("_", " ").title(),
            "score": score,
            "percentage": score * 10
        }
        for key, score in evaluation.get("criteria_scores", {}).items()
    ]

    context = {
        "submission": submission,
        "criteria_results": criteria_results,
        "strengths": evaluation.get("strengths", []),
        "improvements": evaluation.get("improvements", []),
    }

    return render(
        request,
        "adminpanel/submissions/detail.html",
        context
    )

@login_required
def submission_result(request, submission_id):
    submission = get_object_or_404(
        Submission,
        id=submission_id,
        user=request.user,
        is_deleted=False
    )

    # Optional: block hidden submissions
    if submission.status == "hidden":
        messages.error(request, "This submission is no longer visible.")
        return redirect("submission_list")

    return render(request, "submissions/result.html", {
        "submission": submission
    })



@admin_required
@require_POST
def admin_submission_action(request, pk):
    submission = get_object_or_404(Submission, pk=pk)
    action = request.POST.get("action")

    if action == "approve":
        submission.status = "approved"

    elif action == "hide":
        submission.status = "hidden"

    elif action == "flag":
        submission.status = "flagged"

    elif action == "delete":
        submission.is_deleted = True
        submission.save()
        return JsonResponse({"success": True, "status": "deleted"})

    else:
        return JsonResponse({"success": False})

    submission.save()

    return JsonResponse({
        "success": True,
        "status": submission.status
    })


@admin_required
def admin_leaderboard_view(request):
    leaderboard = (
        Submission.objects
        .filter(is_deleted=False)
        .values("user__id", "user__username")
        .annotate(
            avg_score=Avg("score"),
            total_submissions=Count("id"),
            approved_count=Count("id", filter=Q(status="approved")),
            flagged_count=Count("id", filter=Q(status="flagged")),
        )
        .order_by("-avg_score", "-approved_count")
    )

    return render(
        request,
        "adminpanel/leaderboard/leaderboard.html",
        {"leaderboard": leaderboard}
    )

@admin_required
def admin_pending_submissions(request):
    submissions = (
        Submission.objects
        .filter(status="pending", is_deleted=False)
        .select_related("user", "challenge")
        .order_by("-created_at")
    )

    return render(
        request,
        "adminpanel/submissions/pending_list.html",
        {"submissions": submissions}
    )

@admin_required
def admin_flagged_submissions(request):
    submissions = (
        Submission.objects
        .filter(status="flagged", is_deleted=False)
        .select_related("user", "challenge")
        .order_by("-created_at")
    )

    return render(
        request,
        "adminpanel/submissions/flagged_list.html",
        {"submissions": submissions}
    )

@admin_required
@require_POST
def set_today_challenge(request, challenge_id):
    challenge = get_object_or_404(Challenge, id=challenge_id)

    # Clear previous today mission
    Challenge.objects.filter(is_today=True).update(is_today=False)

    challenge.is_today = True
    challenge.save()

    return JsonResponse({
        "success": True,
        "today_id": challenge.id
    })


