from django.urls import path
from . import views

app_name = 'blogs'
urlpatterns = [
    path('', views.home, name='home'),
    path('posts/new/', views.post_form, name='new'),
    path('posts/<int:post_id>/edit/', views.post_form, name='edit'),
]
