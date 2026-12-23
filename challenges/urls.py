"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.urls import path,include
from . import views
from .views import challenge_list

urlpatterns = [
    path('',views.landing,name='landing'),
    path('challenge-details/<int:challenge_id>/',views.challenge_detail_view,name='challenge_details'),
    path('challenge-list/',challenge_list,name='challenge_list'),
    path("ai-preview/", views.ai_preview, name="ai_preview"),

]
