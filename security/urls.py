"""
URL-маршруты для приложения защиты от форсированного веб-браузинга.
"""

from django.urls import path
from . import views

app_name = 'security'

urlpatterns = [
    path('', views.index, name='index'),
    path('flowchart/', views.flowchart, name='flowchart'),
]
