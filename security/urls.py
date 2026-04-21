"""
URL-маршруты для приложения защиты от форсированного веб-браузинга.
"""

from django.urls import path
from . import views

app_name = 'security'

urlpatterns = [
    # Главная страница с результатами анализа и графиками
    path('', views.index, name='index'),
]
