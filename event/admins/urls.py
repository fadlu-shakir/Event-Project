from django.urls import path
from admins.views import*

app_name = 'admins'

urlpatterns = [
    path('',AdminDashboardView.as_view(), name='dashboard'),
    path('users/',UserListView.as_view(), name='user_list'),
    path('events/',EventManageListView.as_view(), name='event_list'),
    path('create/',EventCreateView.as_view(), name='event_create'),
    path('edit/<int:pk>/',EventUpdateView.as_view(), name='event_update'),
    path('delete/<int:pk>/',EventDeleteView.as_view(), name='event_delete'),
]
