from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import TemplateView, ListView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import UserPassesTestMixin
from events.models import Event, EventRegistration, ECertificate
from users.models import CustomUser
from .forms import EventForm
from django.http import HttpResponse
from django.views.generic import View
from django.contrib import messages
from django.http import HttpResponse
from admins.views import *

class AdminRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_staff

class AdminDashboardView(AdminRequiredMixin, TemplateView):
    template_name = 'dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_events'] = Event.objects.count()
        context['total_users'] = CustomUser.objects.count()
        context['total_registrations'] = EventRegistration.objects.count()
        context['recent_events'] = Event.objects.order_by('-created_at')[:5]
        return context

# User Management
class UserListView(AdminRequiredMixin, ListView):
    model = CustomUser
    template_name = 'user_list.html'
    context_object_name = 'users_list'

# Event Management
class EventManageListView(AdminRequiredMixin, ListView):
    model = Event
    template_name = 'event_list.html'
    context_object_name = 'events'

class EventCreateView(AdminRequiredMixin, CreateView):
    model = Event
    form_class = EventForm
    template_name = 'event_form.html'
    success_url = reverse_lazy('admins:event_list')

class EventUpdateView(AdminRequiredMixin, UpdateView):
    model = Event
    form_class = EventForm
    template_name = 'event_form.html'
    success_url = reverse_lazy('admins:event_list')

class EventDeleteView(AdminRequiredMixin, DeleteView):
    model = Event
    template_name = 'event_confirm_delete.html'
    success_url = reverse_lazy('admins:event_list')



