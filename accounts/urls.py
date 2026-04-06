from django.urls import path
from .views import RegisterView, VerifyEmailOTPView, RequestEmailOTPView 

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('otp/request/', RequestEmailOTPView.as_view(), name='otp_request'),
    path('otp/verify/', VerifyEmailOTPView.as_view(), name='otp_verify'),
]