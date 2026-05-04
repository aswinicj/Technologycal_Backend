from django.db import models

class Job(models.Model):
    CATEGORY_CHOICES = [
        ('Marketing', 'Marketing'),
        ('Development', 'Development'),
        ('Product', 'Product'),
    ]
    TYPE_CHOICES = [
        ('Full Time', 'Full Time'),
        ('Part Time', 'Part Time'),
        ('Remote', 'Remote'),
    ]
    title = models.CharField(max_length=200)
    location = models.CharField(max_length=200)
    type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    category = models.CharField(max_length=100, choices=CATEGORY_CHOICES)
    description = models.TextField(default="Lorem Ipsum is simply dummy text.")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class JobApplication(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    job_title = models.CharField(max_length=200)
    message = models.TextField(blank=True)
    applied_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} → {self.job_title}"

class ContactMessage(models.Model):
    full_name = models.CharField(max_length=200)
    email = models.EmailField()
    company = models.CharField(max_length=200, blank=True)
    subject = models.CharField(max_length=300)
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} - {self.subject}"

class NewsletterSubscriber(models.Model):
    email = models.EmailField(unique=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email
    
class PlanOrder(models.Model):
    DURATION_CHOICES = [
        ('Monthly', 'Monthly'),
        ('Yearly', 'Yearly'),
    ]
    plan_name = models.CharField(max_length=100)  # Super, Supreme, Standard
    price = models.CharField(max_length=20)
    duration = models.CharField(max_length=20, choices=DURATION_CHOICES)
    ordered_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.plan_name} - {self.duration}"    
    

class PlanOrder(models.Model):
    DURATION_CHOICES = [
        ('Monthly', 'Monthly'),
        ('Yearly', 'Yearly'),
    ]
    plan_name = models.CharField(max_length=100)
    price = models.CharField(max_length=20)
    duration = models.CharField(max_length=20, choices=DURATION_CHOICES)
    user_name = models.CharField(max_length=200, blank=True, default="Guest")  
    user_email = models.EmailField(blank=True, default="")                     
    ordered_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.plan_name} - {self.user_name}" 
    


class UserProfile(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=256)  
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.email})"    