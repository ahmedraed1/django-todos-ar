from django.urls import path
from . import views

app_name = 'todos'
urlpatterns = [
    path('', views.todo_list, name='todo_list'),
    path('toggle/<int:todo_id>/', views.todo_toggle, name='todo_toggle'),
    path('delete/<int:todo_id>/', views.todo_delete, name='todo_delete'),
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('edit/<int:todo_id>/', views.todo_edit, name='todo_edit'),
    path('dashboard/users/', views.admin_users, name='admin_users'),
    path('dashboard/users/toggle-staff/<int:user_id>/', views.admin_user_toggle_staff, name='admin_user_toggle_staff'),
    path('dashboard/users/toggle-superuser/<int:user_id>/', views.admin_user_toggle_superuser, name='admin_user_toggle_superuser'),
    path('dashboard/users/delete/<int:user_id>/', views.admin_user_delete, name='admin_user_delete'),
    path('logout/', views.user_logout, name='user_logout'),
]