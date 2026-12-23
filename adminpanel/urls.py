from django.urls import path
from . import views

urlpatterns = [

    # Admin Dashboard
    path(
        "dashboard/",
        views.admin_dashboard,
        name="admin_dashboard"
    ),

    # Challenge Management
    path(
        "challenges/",
        views.admin_challenge_list,
        name="admin_challenge_list"
    ),

    path("challenges/create/", views.admin_challenge_create, name="admin_challenge_create"),

    path("challenges/edit/<int:challenge_id>/", views.admin_challenge_edit, name="admin_challenge_edit"),


    path(
        "challenges/<int:challenge_id>/toggle/",
        views.toggle_challenge_status,
        name="admin_toggle_challenge"
    ),

    
    path(
        "challenges/<int:challenge_id>/delete/",
        views.delete_challenge,
        name="admin_delete_challenge"
    ),

    path(
        "submissions/",
        views.admin_submission_list,
        name="admin_submission_list"
    ),

    path("submissions/", views.admin_submission_list, name="admin_submission_list"),
    path("submissions/<int:pk>/", views.admin_submission_detail, name="admin_submission_detail"),
    path(
    "submissions/<int:pk>/action/",
    views.admin_submission_action,
    name="admin_submission_action"
),
    path("leaderboard/", views.admin_leaderboard_view, name="admin_leaderboard"),

    path("submissions/pending/", views.admin_pending_submissions, name="admin_pending_submissions"),
    path("submissions/flagged/", views.admin_flagged_submissions, name="admin_flagged_submissions"),
   path(
    "challenges/<int:challenge_id>/set-today/",
    views.set_today_challenge,
    name="admin_set_today_challenge"
),
]
