from django.contrib import admin
from django.urls import path, include
from api import views

urlpatterns = [
    path('admin/',        admin.site.urls),
    path('api/',          include('api.urls')),
    path('admin-login/',  views.admin_login_page), 
    path('',              views.admin_dashboard_view),
]