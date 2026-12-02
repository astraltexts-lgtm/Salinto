"""
URL configuration for salinto_project.

Self-contained vertical slices (one app per screen):
  - landing/        -> Public marketing landing page
  - login/          -> Authentication (Login, Logout)
  - register/       -> Registration
  - home/           -> Company directory, search, filtering, and shared domain models
  - company_detail/ -> Company profile, reviews, salaries, follow, voting, flagging
  - compare/        -> Side-by-side company comparison tool
  - profiles/       -> User profile, followed companies, review management
  - user_settings/  -> User notification preferences
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('landing.urls')),
    path('', include('login.urls')),
    path('', include('register.urls')),
    path('', include('home.urls')),
    path('', include('company_detail.urls')),
    path('', include('compare.urls')),
    path('', include('profiles.urls')),
    path('', include('user_settings.urls')),
]
