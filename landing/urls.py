from django.urls import path

from . import views

app_name = 'landing'

urlpatterns = [
    path('landing/', views.landing_view, name='landing'),
]
