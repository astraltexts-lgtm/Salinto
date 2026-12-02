from django.urls import path

from . import views

app_name = 'compare'

urlpatterns = [
    path('compare/', views.compare_companies_view, name='compare'),
]
