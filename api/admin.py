from django.contrib import admin
from .models import Job, JobApplication, ContactMessage, NewsletterSubscriber, PlanOrder

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'type', 'location', 'is_active']
    list_filter = ['category', 'type', 'is_active']
    list_editable = ['is_active']

@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'job_title', 'applied_at']

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'email', 'subject', 'sent_at']

@admin.register(NewsletterSubscriber)
class NewsletterAdmin(admin.ModelAdmin):
    list_display = ['email', 'subscribed_at']

@admin.register(PlanOrder)
class PlanOrderAdmin(admin.ModelAdmin):
    list_display = ['plan_name', 'price', 'duration', 'ordered_at']