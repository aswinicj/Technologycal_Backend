from django.urls import path
from . import views

urlpatterns = [
    path('apply/',                views.apply_job),
    path('contact/',              views.contact_form),
    path('newsletter/',           views.newsletter_subscribe),
    path('applications/',         views.get_applications),
    path('contacts/',             views.get_contacts),
    path('newsletters/',          views.get_newsletters),
    path('jobs/',                 views.get_jobs),
    path('jobs/add/',             views.add_job),
    path('jobs/delete/<int:pk>/', views.delete_job),
    path('order/',                views.order_plan),
    path('orders/',               views.get_orders),
    path('register/',             views.register_user),
    path('login/',                views.login_user),
    path('me/',                   views.me_view),
    path('logout/',               views.admin_logout),   
]