import uuid
from django.db import models
from django.conf import settings

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name

class Speaker(models.Model):
    name = models.CharField(max_length=200)
    bio = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name

class Event(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='events')
    speakers = models.ManyToManyField(Speaker, related_name='events', blank=True)
    title = models.CharField(max_length=200)
    description = models.TextField()
    date = models.DateField()
    time = models.TimeField()
    price=models.DecimalField(decimal_places=2,max_digits=7)    
    is_free=models.BooleanField(default=False)    
    location = models.CharField(max_length=255, help_text="Virtual meeting link or physical location")
    capacity = models.PositiveIntegerField(help_text="Maximum number of attendees")
    image = models.URLField(max_length=500, blank=True, null=True, help_text="URL of the event image")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class EventRegistration(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='registrations')
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='registrations')
    registration_date = models.DateTimeField(auto_now_add=True)
    unique_ticket_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    is_paid = models.BooleanField(default=False)
    razr_pay_oder_id=models.CharField(max_length=100,null=True)
    
    class Meta:
        unique_together = ('user', 'event')

    def __str__(self):
        return f"{self.user.username} - {self.event.title}"

