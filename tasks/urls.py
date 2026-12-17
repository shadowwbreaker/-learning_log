from django.urls import path
from . import views

app_name = 'tasks'
urlpatterns = [
    path('', views.home, name='home'),
    path('tasks/', views.task_list, name='list'),
    path('tasks/new/', views.task_form, name='new'),
    path('tasks/<int:task_id>/edit/', views.task_form, name='edit'),
    path('tasks/<int:task_id>/delete/', views.delete, name='delete'),
    path('tasks/<int:task_id>/toggle/', views.toggle, name='toggle'),
]
