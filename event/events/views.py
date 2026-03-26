from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib import messages
from django.views.generic import ListView, DetailView, TemplateView, CreateView, View
from django.contrib.auth.mixins import LoginRequiredMixin
from users.models import CustomUser
from .models import Event, Category, EventRegistration
from django.db.models import Q
from events.urls import*
import razorpay
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.cache import never_cache


RAZR_KEY_ID="rzp_test_SVprlvzbeeL2rx"
RAZR_SECRET_KEY="80Pv2pjVA66VdNxFUcWpU1C2"

def signin_required(fn):
    def inner(request,*args,**kwargs):
        if request.user.is_authenticated:
            return fn(request,*args,**kwargs)
        else:
            messages.warning(request,"Please Login First!!")
            return redirect('users:login')
    return inner    
decorators=[signin_required,never_cache]


class HomeView(TemplateView):
    template_name = 'events/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['upcoming_events'] = Event.objects.order_by('date')[:3]
        return context
    
class EventListView(ListView):
    model = Event
    template_name = 'events/event_list.html'
    context_object_name = 'events'
    ordering = ['date']

class EventDetailView(DetailView):
    model = Event
    template_name = 'events/event_detail.html'
    context_object_name = 'event'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if self.request.user.is_authenticated:
            context['is_registered'] = EventRegistration.objects.filter(
                event=self.object,
                user=self.request.user
            ).exists()
        return context
    
@method_decorator(decorators,name="dispatch")  
class EventRegistrationView(LoginRequiredMixin, CreateView):
    model = EventRegistration
    fields = []
    template_name = 'events/event_register_confirm.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['event'] = Event.objects.get(id=self.kwargs['pk'])
        return context

    def form_valid(self, form):
        event = Event.objects.get(pk=self.kwargs['pk'])
        user = self.request.user
        total=event.price
        # Check already registered
        if EventRegistration.objects.filter(user=user, event=event).exists():
            messages.warning(self.request, "You are already registered.")
            return redirect('events:event_detail', pk=event.pk)

        # Check capacity
        if EventRegistration.objects.filter(event=event).count() >= event.capacity:
            messages.error(self.request, "Event is fully booked.")
            return redirect('events:event_detail', pk=event.pk)

        # PAID EVENT
        if not event.is_free and total > 0:
            client = razorpay.Client(auth=(RAZR_KEY_ID, RAZR_SECRET_KEY))

            payment = client.order.create({
                "amount": int(total * 100),  
                "currency": "INR",
                "receipt": f"event_{event.id}_{user.id}"
            })
            
            # Save the registration so PaymentVerify can find it
            form.instance.user = user
            form.instance.event = event
            form.instance.is_paid = False
            form.instance.razr_pay_oder_id = payment.get("id")
            form.save()

            context = {
                "razr_key_id": RAZR_KEY_ID,
                "amount": int(total * 100),  
                "order_id": payment.get("id"),     
                "event": event
            }

            return render(self.request, "events/payment.html",context)
            
        # FREE EVENT
        form.instance.user = user
        form.instance.event = event
        form.instance.is_paid = True

        messages.success(self.request, f"Registered for {event.title}!")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('events:home')

@method_decorator(csrf_exempt,name="dispatch")
class PaymentVerify(View):
    def post(self,request):
        client = razorpay.Client(auth=(RAZR_KEY_ID, RAZR_SECRET_KEY))
        
        try:
            client.utility.verify_payment_signature(request.POST.dict())
            razr_pay_oder_id=request.POST.get('razorpay_order_id')
            order_instance=EventRegistration.objects.get(razr_pay_oder_id=razr_pay_oder_id)
            order_instance.is_paid=True
            order_instance.save()
            messages.success(request, "Payment successful! Registration completed.")
        except Exception as e:
            messages.error(request, "Payment verification failed!")
            
        return redirect('events:home')

class GalleryView(ListView):
    model = Event
    template_name = 'events/gallery.html'
    context_object_name = 'events'
    
    def get_queryset(self):
        return Event.objects.exclude(image='')
