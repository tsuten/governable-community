from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('channels/<int:pk>/', views.home, name='channel_detail'),
]
