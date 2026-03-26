from django.urls import path
from django.contrib.auth.views import LogoutView
from users.views import *

app_name = 'users'

urlpatterns = [
    path('register/',UserRegistrationView.as_view(), name='register'),
    path('login/',UserLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(next_page='/'), name='logout'),
    path('otp/',OtpView.as_view(),name="otp"),
    path('profile/',UserProfileView.as_view(), name='profile'),
    path('entry-pass-preview/', PassPreviewView.as_view(), name='pass_preview'),
    path('entry-pass_all/',AllEntryPassesDownloadView.as_view(), name='all_entry_passes'),
]
