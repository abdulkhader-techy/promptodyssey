from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Challenge
from submissions.models import Submission
from accounts.models import Profile
from .utils import evaluate_prompt_llm, parse_evaluation_json
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
import requests
from django.conf import settings
from django.utils.timezone import now 
from datetime import timedelta 

# Create your views here.
def landing(request):
  return render(request,'challenges/index.html')

@login_required
def challenge_detail_view(request, challenge_id):
    challenge = get_object_or_404(
        Challenge,
        id=challenge_id,
        is_active=True
    )

    if request.method == "POST":
        prompt_text = request.POST.get("user_prompt", "").strip()

        if challenge.is_today:
            if submission := Submission.objects.filter(
                user=request.user,
                challenge=challenge
            ).exists():
                messages.error(request, "You have already attempted today’s mission.")
                return redirect("challenge_details", challenge.id)

            if challenge.daily_date and now().date() != challenge.daily_date:
                messages.error(request, "Today’s Mission has expired.")
                return redirect("challenge_details", challenge.id)

        if not prompt_text:
            messages.error(request, "Prompt cannot be empty.")
            return redirect("challenge_details", challenge_id=challenge.id)

        raw_eval = evaluate_prompt_llm(prompt_text, challenge)
        evaluation = parse_evaluation_json(raw_eval)

        submission = Submission.objects.create(
            user=request.user,
            challenge=challenge,
            prompt_text=prompt_text,
            score=evaluation["total_score"],
            feedback=evaluation["final_feedback"],
            evaluation_data=evaluation 
        )

        profile = request.user.profile
        first_submission = Submission.objects.filter(
            user=request.user,
            challenge=challenge
        ).order_by("created_at").first()

        if first_submission and first_submission.id == submission.id:
            profile.xp += challenge.xp_reward
            profile.level = (profile.xp // 100) + 1
            
            # STREAK logic
            if challenge.is_today:
                today_date = now().date()
                last_date = profile.last_streak_date
                
                # If first time or streak was broken (greater than 1 day gap)
                if not last_date or (today_date - last_date).days > 1:
                     profile.current_streak = 1
                
                # If consecutive day (1 day gap)
                elif (today_date - last_date).days == 1:
                    profile.current_streak += 1
                
                # Update max streak
                if profile.current_streak > profile.longest_streak:
                    profile.longest_streak = profile.current_streak
                
                # Update last date (even if same day, though we guard against double XP above)
                profile.last_streak_date = today_date

            profile.save()

        messages.success(request, "Prompt evaluated successfully!")
        return redirect("submission_result", submission_id=submission.id)


    # GET request
    latest_submission = Submission.objects.filter(
        user=request.user,
        challenge=challenge
    ).order_by("-created_at").first()

    return render(request, "challenges/challenge_detail.html", {
    "challenge": challenge,
    "submission": latest_submission,
    })


@login_required
def challenge_list(request):
    from .utils import refresh_daily_challenges
    refresh_daily_challenges()
    
    sort = request.GET.get("sort", "date")
    difficulty = request.GET.get("difficulty")
    status = request.GET.get("status", "all")

    challenges = Challenge.objects.filter(is_active=True)

    # Difficulty filter
    if difficulty in ["easy", "medium", "hard"]:
        challenges = challenges.filter(difficulty__iexact=difficulty)

    # Attempted / Not Attempted filter
    attempted_ids = Submission.objects.filter(
        user=request.user
    ).values_list("challenge_id", flat=True)

    if status == "attempted":
        challenges = challenges.filter(id__in=attempted_ids)
    elif status == "not_attempted":
        challenges = challenges.exclude(id__in=attempted_ids)

    # Sorting
    if sort == "difficulty":
        challenges = challenges.order_by("difficulty", "-created_at")
    else:
        challenges = challenges.order_by("-created_at")

    return render(request, "challenges/challenge_list.html", {
        "challenges": challenges,
    })

@csrf_exempt
@require_POST
def ai_preview(request):
    prompt_text = request.POST.get("prompt", "").strip()

    if not prompt_text:
        return JsonResponse({
            "success": False,
            "output": "Prompt is empty."
        })

    headers = {
        "Authorization": f"Bearer {settings.HUGGINGFACE_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "meta-llama/Llama-3.1-8B-Instruct",
        "messages": [
            {
                "role": "user",
                "content": prompt_text
            }
        ],
        "max_tokens": 200,
        "temperature": 0.7,
        "top_p": 0.9
    }

    response = requests.post(
        "https://router.huggingface.co/v1/chat/completions",
        headers=headers,
        json=payload,
        timeout=60
    )

    if response.status_code != 200:
        return JsonResponse({
            "success": False,
            "output": f"HF Error {response.status_code}: {response.text}"
        })

    data = response.json()
    output_text = data["choices"][0]["message"]["content"]

    return JsonResponse({
        "success": True,
        "output": output_text
    })



