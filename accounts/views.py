from django.shortcuts import render , redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.utils.timezone import now
from accounts.models import Profile
from challenges.models import Challenge
from submissions.models import Submission
from django.db.models import OuterRef, Subquery


# Create your views here.
def login_view(request):
  if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            if user.is_staff:
                return redirect("admin_dashboard")
            else:
                return redirect("user_dashboard")
        else:
            messages.error(request, "Invalid username or password")
            return redirect('login')

  return render(request, 'accounts/login.html')

def logout_view(request):
  logout(request)
  return redirect('login')

def register_view(request):
  if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('register')

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(request, "Identity created. Please login.")
        return redirect('login')

  return render(request, 'accounts/register.html')

@login_required
def user_dashboard(request):
    user = request.user
    profile = user.profile

    submissions = Submission.objects.filter(
        user=user
    ).select_related("challenge")

    # Challenges already completed
    completed_challenge_ids = submissions.values_list(
        "challenge_id", flat=True
    ).distinct()

    # 🎯 Priority Mission = next uncompleted active challenge
    today_challenge = Challenge.objects.filter(
    is_today=True,
    is_active=True
    ).first()

    # Check if user already completed today's mission
    today_completed = False
    if today_challenge:
        today_completed = submissions.filter(
            challenge=today_challenge
        ).exists()

    # Completed count
    completed_challenges = completed_challenge_ids.count()

    # Recent activity
    recent_submissions = submissions.order_by("-created_at")[:3]

    higher_xp_count = Profile.objects.filter(
        xp__gt=profile.xp
    ).count()

    global_rank = higher_xp_count + 1


    context = {
        "profile": profile,
        "today": now(),

        "today_challenge": today_challenge,
        "today_completed": today_completed,

        "completed_challenges": completed_challenges,
        "recent_submissions": recent_submissions,
        "global_rank": global_rank,
    }


    return render(request, "accounts/user_dashboard.html", context)

@login_required
def profile_view(request):
    profile = request.user.profile

    if request.method == "POST":
        if "profile_image" in request.FILES:
            profile.profile_image = request.FILES["profile_image"]

        email = request.POST.get("email")
        if email:
            request.user.email = email
            request.user.save()

        profile.save()  # ✅ always save profile

        messages.success(request, "Profile updated successfully")
        return redirect("profile")

    return render(request, "accounts/profile.html", {
        "profile": profile
    })




