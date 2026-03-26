from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView, View
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import CustomUser
from .forms import CustomUserCreationForm
from events.models import EventRegistration
from django.contrib import messages
from django.core.mail import send_mail

import io
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors


def send_otp(user_instance):
    user_instance.generate_otp()
    #send_mail
    send_mail(    
        subject="Django App Authentication - OTP",
        message=f"Your generated otp is : {user_instance.otp}",
        from_email="fadlushakir8@gmail.com",
        recipient_list=[user_instance.email],
        fail_silently=False
    )


class UserRegistrationView(CreateView):
    form_class = CustomUserCreationForm
    template_name = 'users/register.html'
    success_url = reverse_lazy('users:login')
    def post(self, request):
        form_data = CustomUserCreationForm(request.POST)  # ✅ correct

        if form_data.is_valid():
            user = form_data.save(commit=False)
            user.is_active = False
            user.save()

            send_otp(user)

            messages.success(request, "Submitted successfully")
            return redirect('users:otp')

        messages.error(request, "Some kind of error occurred")
        return render(request, "users/register.html", {"form": form_data})

class OtpView(View):
    def get(self,request):
        messages.success(request,"OTP shared")
        return render(request,"otp_verification.html")
    def post(self,request):
        otpval=request.POST.get('otpnum')
        try:
            user_instance=CustomUser.objects.get(otp=otpval)
            user_instance.is_valid=True
            user_instance.is_active=True
            user_instance.otp=None
            user_instance.save()
            messages.success(request,"User Registration Completed!!")
            return redirect('events:home')
        except:
            messages.warning(request,"invalid OTP")
            return redirect('users:otp')



class UserLoginView(LoginView):
    template_name = 'users/login.html'
    redirect_authenticated_user = True


class UserProfileView(LoginRequiredMixin, TemplateView):
    template_name = 'users/profile.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['registrations'] = EventRegistration.objects.filter(user=self.request.user).order_by('-registration_date')
        return context

class PassPreviewView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        registrations = EventRegistration.objects.filter(user=request.user).order_by('event__date')
        if not registrations.exists():
            return redirect('users:profile')
        return render(request, 'users/pass_preview.html', {'registrations': registrations})

class AllEntryPassesDownloadView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        registrations = EventRegistration.objects.filter(user=self.request.user).order_by('event__date')
        
        if not registrations.exists():
            return redirect('users:profile')
            
        buffer = io.BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        
        # Poster Theme Colors
        dark_blue = colors.HexColor('#0b132b') # Very deep blue for background
        bright_red = colors.HexColor('#E63946')
        accent_blue = colors.HexColor('#A8DADC') # Light cyan for subtext
        white = colors.white
        
        def draw_poster_template():
            # 1. Full Page Dark Background (with a small white margin for printer safety)
            p.setFillColor(dark_blue)
            p.rect(20, 20, 572, 752, fill=1, stroke=0)
            
            # 2. Outer Decorative Red Inset Border
            p.setStrokeColor(bright_red)
            p.setLineWidth(3)
            p.rect(35, 35, 542, 722, fill=0, stroke=1)
            
            # Inner thin white border for a layered look
            p.setStrokeColor(white)
            p.setLineWidth(0.5)
            p.rect(42, 42, 528, 708, fill=0, stroke=1)
            
            # 3. Top VIP Header
            p.setFillColor(bright_red)
            p.setFont("Helvetica-Bold", 14)
            p.drawCentredString(306, 710, "OFFICIAL VIP LINEUP")
            
            # 4. Main Event Title
            p.setFillColor(white)
            p.setFont("Helvetica-Bold", 55)
            p.drawCentredString(306, 650, "VIRTUAL FEST")
            
            # 5. Attendee Section (Guest of Honor)
            p.setFillColor(accent_blue)
            p.setFont("Helvetica", 14)
            p.drawCentredString(306, 600, "EXCLUSIVELY RESERVED FOR:")
            
            p.setFillColor(white)
            p.setFont("Helvetica-Bold", 30)
            attendee_name = f"{request.user.get_full_name() or request.user.username}".upper()
            p.drawCentredString(306, 565, attendee_name)
            
            # Divider
            p.setStrokeColor(bright_red)
            p.setLineWidth(2)
            p.line(150, 540, 462, 540)
            
            # Schedule Title
            p.setFillColor(bright_red)
            p.setFont("Helvetica-Bold", 20)
            p.drawCentredString(306, 500, "YOUR EVENT SCHEDULE")
            
            # Footer
            p.setFillColor(accent_blue)
            p.setFont("Helvetica", 11)
            p.drawCentredString(306, 70, "PRESENT THIS DIGITAL POSTER AT THE VENUE FOR VIP ACCESS")
            
            p.setStrokeColor(bright_red)
            p.setLineWidth(1)
            p.line(150, 60, 462, 60)
            
        draw_poster_template()
        
        # Schedule Iteration
        y_pos = 440
        for reg in registrations:
            # Check if page is full
            if y_pos < 120:
                p.showPage()
                draw_poster_template()
                y_pos = 440
                
            title = reg.event.title.upper()
            if len(title) > 35:
                title = title[:32] + "..."
                
            # Event Title
            p.setFillColor(white)
            p.setFont("Helvetica-Bold", 20)
            p.drawCentredString(306, y_pos, title)
            
            # Event Date & Time
            p.setFillColor(accent_blue)
            p.setFont("Helvetica", 14)
            try:
                date_str = reg.event.date.strftime("%B %d, %Y")
                time_str = reg.event.time.strftime("%I:%M %p")
            except AttributeError:
                date_str = str(reg.event.date)
                time_str = str(reg.event.time)
                
            datetime_str = f"{date_str}   |   {time_str}"
            p.drawCentredString(306, y_pos - 25, datetime_str)
            
            # Decorative dots separator
            p.setFillColor(bright_red)
            p.setFont("Helvetica", 12)
            p.drawCentredString(306, y_pos - 45, "•   •   •")
            
            y_pos -= 80
            
        p.save()
        
        buffer.seek(0)
        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = 'inline; filename="vip_event_poster.pdf"'
        return response
