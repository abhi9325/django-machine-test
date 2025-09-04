from django.urls import path
from . import views

urlpatterns = [


    path('users/register/', views.register_user, name='user-register'),
    path('clients/', views.list_clients, name='client-list'),
    path('clients/create/', views.create_client, name='client-create'),
    path('clients/<int:pk>/', views.retrieve_client, name='client-retrieve'),
    path('clients/<int:pk>/update/', views.update_client, name='client-update'),
    path('clients/<int:pk>/delete/', views.delete_client, name='client-delete'),
    path('clients/<int:client_id>/projects/create/', views.create_project, name='project-create'),
    path('projects/', views.list_user_projects, name='project-list'),
]
