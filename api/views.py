import hashlib
import jwt
from datetime import datetime, timedelta
from django.conf import settings
from django.shortcuts import render, redirect      
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from .models import Job, JobApplication, ContactMessage, NewsletterSubscriber, PlanOrder, UserProfile
from .serializers import (
    JobSerializer, JobApplicationSerializer,
    ContactMessageSerializer, NewsletterSerializer,
    PlanOrderSerializer, UserProfileSerializer
)


# ═══════════════════════════════════════════════
#  ADMIN CREDENTIALS
# ═══════════════════════════════════════════════
ADMIN_EMAIL    = "aswini@gmail.com"  
ADMIN_PASSWORD = "aswin123"             


# ═══════════════════════════════════════════════
#  HELPERS
# ═══════════════════════════════════════════════

def hash_password(raw):
    return hashlib.sha256(raw.encode()).hexdigest()


def generate_token(user):
    payload = {
        'user_id': user.id,
        'name':    user.name,
        'email':   user.email,
        'exp':     datetime.utcnow() + timedelta(days=7),
        'iat':     datetime.utcnow(),
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')


def verify_token(request):
    auth = request.headers.get('Authorization', '')
    if not auth.startswith('Bearer '):
        return None, 'Token missing'
    try:
        payload = jwt.decode(
            auth.split(' ')[1],
            settings.SECRET_KEY,
            algorithms=['HS256']
        )
        return payload, None
    except jwt.ExpiredSignatureError:
        return None, 'Token expired'
    except jwt.InvalidTokenError:
        return None, 'Invalid token'


# ═══════════════════════════════════════════════
#  ADMIN LOGIN PAGE
# ═══════════════════════════════════════════════

def admin_login_page(request):
   
    if request.session.get('is_admin'):
        return redirect('/')

    error = None

    if request.method == 'POST':
        email    = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()

        if email == ADMIN_EMAIL and password == ADMIN_PASSWORD:
            request.session['is_admin'] = True
            return redirect('/')
        else:
            error = 'Invalid email or password.'

    return render(request, 'admin_login.html', {'error': error})


# ═══════════════════════════════════════════════
#  ADMIN DASHBOARD VIEW
# ═══════════════════════════════════════════════

def admin_dashboard_view(request):
   
    if not request.session.get('is_admin'):
        return redirect('/admin-login/')

    context = {
        'applications':  JobApplication.objects.all().order_by('-applied_at'),
        'contacts':      ContactMessage.objects.all().order_by('-sent_at'),
        'jobs':          Job.objects.all().order_by('-created_at'),
        'orders':        PlanOrder.objects.all().order_by('-ordered_at'),
        'app_count':     JobApplication.objects.count(),
        'contact_count': ContactMessage.objects.count(),
        'job_count':     Job.objects.filter(is_active=True).count(),
        'order_count':   PlanOrder.objects.count(),
    }
    return render(request, 'admin_dashboard.html', context)


# ═══════════════════════════════════════════════
#  ADMIN LOGOUT
# ═══════════════════════════════════════════════

@api_view(['POST'])
@permission_classes([AllowAny])
def admin_logout(request):
    request.session.flush()
    return Response({'message': 'Logged out'})


# ═══════════════════════════════════════════════
#  AUTH — REGISTER
# ═══════════════════════════════════════════════

@api_view(['POST'])
@permission_classes([AllowAny])
def register_user(request):
    name     = request.data.get('name', '').strip()
    email    = request.data.get('email', '').strip().lower()
    password = request.data.get('password', '').strip()

    if not name or not email or not password:
        return Response({'error': 'Name, email, password அனைத்தும் தேவை.'}, status=400)

    if len(password) < 6:
        return Response({'error': 'Password குறைந்தது 6 characters இருக்கணும்.'}, status=400)

    if UserProfile.objects.filter(email=email).exists():
        return Response({'error': 'இந்த email already registered.'}, status=400)

    user = UserProfile.objects.create(
        name=name,
        email=email,
        password=hash_password(password)
    )

    token = generate_token(user)

    return Response({
        'message': 'Registration successful!',
        'token': token,
        'user': {
            'id':    user.id,
            'name':  user.name,
            'email': user.email,
        }
    }, status=201)


# ═══════════════════════════════════════════════
#  AUTH — LOGIN
# ═══════════════════════════════════════════════

@api_view(['POST'])
@permission_classes([AllowAny])
def login_user(request):
    email    = request.data.get('email', '').strip().lower()
    password = request.data.get('password', '').strip()

    if not email or not password:
        return Response({'error': 'Email  password .'}, status=400)

    try:
        user = UserProfile.objects.get(email=email)
    except UserProfile.DoesNotExist:
        return Response({'error': 'Invalid email or password.'}, status=401)

    if user.password != hash_password(password):
        return Response({'error': 'Invalid email or password.'}, status=401)

    token = generate_token(user)

    return Response({
        'message': 'Login successful!',
        'token': token,
        'user': {
            'id':    user.id,
            'name':  user.name,
            'email': user.email,
        }
    })


# ═══════════════════════════════════════════════
#  AUTH — ME (Protected)
# ═══════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([AllowAny])
def me_view(request):
    payload, error = verify_token(request)
    if error:
        return Response({'error': error}, status=401)

    return Response({
        'user': {
            'id':    payload['user_id'],
            'name':  payload['name'],
            'email': payload['email'],
        }
    })


# ═══════════════════════════════════════════════
#  JOBS
# ═══════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([AllowAny])
def get_jobs(request):
    jobs = Job.objects.filter(is_active=True).order_by('-created_at')
    return Response(JobSerializer(jobs, many=True).data)


@api_view(['POST'])
@permission_classes([AllowAny])
def add_job(request):
    serializer = JobSerializer(data=request.data)
    if serializer.is_valid():
        job = serializer.save()
        return Response(JobSerializer(job).data, status=201)
    return Response(serializer.errors, status=400)


@api_view(['DELETE'])
@permission_classes([AllowAny])
def delete_job(request, pk):
    try:
        job = Job.objects.get(pk=pk)
        job.delete()
        return Response({'message': 'Deleted'}, status=200)
    except Job.DoesNotExist:
        return Response({'error': 'Job not found'}, status=404)


# ═══════════════════════════════════════════════
#  JOB APPLICATION
# ═══════════════════════════════════════════════

@api_view(['POST'])
@permission_classes([AllowAny])
def apply_job(request):
    serializer = JobApplicationSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({'message': 'Application submitted!'}, status=201)
    return Response(serializer.errors, status=400)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_applications(request):
    apps = JobApplication.objects.all().order_by('-applied_at')
    return Response(JobApplicationSerializer(apps, many=True).data)


# ═══════════════════════════════════════════════
#  CONTACT
# ═══════════════════════════════════════════════

@api_view(['POST'])
@permission_classes([AllowAny])
def contact_form(request):
    serializer = ContactMessageSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({'message': 'Message sent!'}, status=201)
    return Response(serializer.errors, status=400)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_contacts(request):
    contacts = ContactMessage.objects.all().order_by('-sent_at')
    return Response(ContactMessageSerializer(contacts, many=True).data)


# ═══════════════════════════════════════════════
#  NEWSLETTER
# ═══════════════════════════════════════════════

@api_view(['POST'])
@permission_classes([AllowAny])
def newsletter_subscribe(request):
    email = request.data.get('email', '').strip().lower()
    if not email:
        return Response({'error': 'Email தேவை.'}, status=400)
    if NewsletterSubscriber.objects.filter(email=email).exists():
        return Response({'error': 'Already subscribed.'}, status=400)
    NewsletterSubscriber.objects.create(email=email)
    return Response({'message': 'Subscribed successfully!'}, status=201)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_newsletters(request):
    subs = NewsletterSubscriber.objects.all().order_by('-subscribed_at')
    return Response(NewsletterSerializer(subs, many=True).data)


# ═══════════════════════════════════════════════
#  PLAN ORDERS
# ═══════════════════════════════════════════════

@api_view(['POST'])
@permission_classes([AllowAny])
def order_plan(request):
    payload, _ = verify_token(request)
    data = request.data.copy()

    if payload:
        data['user_name']  = payload.get('name', 'Guest')
        data['user_email'] = payload.get('email', '')
    else:
        data['user_name']  = data.get('user_name', 'Guest')
        data['user_email'] = data.get('user_email', '')

    serializer = PlanOrderSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
        return Response({'message': 'Order placed!'}, status=201)
    return Response(serializer.errors, status=400)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_orders(request):
    orders = PlanOrder.objects.all().order_by('-ordered_at')
    return Response(PlanOrderSerializer(orders, many=True).data)