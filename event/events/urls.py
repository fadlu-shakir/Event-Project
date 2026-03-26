from django.urls import path
from events.views import *
from events.views import (
    HomeView, EventListView, EventDetailView, 
    EventRegistrationView, GalleryView,PaymentVerify
)

app_name = 'events'

urlpatterns = [
    path('',HomeView.as_view(), name='home'),
    path('events/',EventListView.as_view(), name='event_list'),
    path('events/<int:pk>/',EventDetailView.as_view(), name='event_detail'),
    path('eventsreg/<int:pk>/',EventRegistrationView.as_view(), name='event_register'),
    path('gallery/',GalleryView.as_view(), name='gallery'),
    path('payment_verify/',PaymentVerify.as_view(), name='pay_verify'),

]
