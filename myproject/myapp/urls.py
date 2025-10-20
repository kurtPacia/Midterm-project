from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('logout/', LogoutView.as_view(next_page='login', http_method_names=['get', 'post']), name='logout'),
    path('exercise/api-calls/', views.api_calls_exercise, name='api_calls_exercise'),
    path('exercise/api-programming/', views.api_programming_exercise, name='api_programming_exercise'),
    path('activities/scripting-exercise2/', views.scripting_exercise2, name='scripting_exercise2'),
    path('exercise/qrcode-authenticator/', views.qrcode_activity, name='qrcode_activity'),
    path('exercise/joke-encrypt-qrcode/', views.joke_encrypt_qrcode, name='joke_encrypt_qrcode'),
    
    # Security Programming URLs
    path('exercise/security/register/', views.security_register, name='security_register'),
    path('exercise/security/login/', views.security_login, name='security_login'),
    path('exercise/security/cipher/', views.security_cipher, name='security_cipher'),
    path('exercise/security/logout/', views.security_logout, name='security_logout'),
]