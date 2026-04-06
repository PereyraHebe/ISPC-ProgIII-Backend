import random
import string
from django.shortcuts import render
from django.core.cache import cache
from django.core.mail import send_mail
from django.conf import settings

from django.shortcuts import render
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import RegisterSerializer, UserSerializer

# Create your views here.

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = (AllowAny,)
    serializer_class = RegisterSerializer

class RequestEmailOTPView(APIView):
    permission_classes = (AllowAny,)

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)
        if user:
            otp_code = "".join(random.choices(string.digits, k=6))
            cache_key = f'email_otp_{user.pk}'
            cache.set(cache_key, otp_code, timeout=600)

            send_mail('Tu código de verificación ISPC',
                f'Tu código de verificación es: {otp_code}\nExpira en 10 minutos.',
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                fail_silently= False,
            )
            return Response({'message': 'Código enviado. Revisá la consola de Django.'})
        
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

class VerifyEmailOTPView(APIView):
    permission_classes = (AllowAny,)

    def post(self, request):
        username = request.data.get('username')
        otp_code = request.data.get('otp_code')
        
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({'error': 'Usuario no encontrado'}, status=status.HTTP_404_NOT_FOUND)

        cache_key = f'email_otp_{user.pk}'
        stored_otp = cache.get(cache_key)

        if not stored_otp:
            return Response({'error': 'El código expiró o no fue solicitado'}, status=status.HTTP_400_BAD_REQUEST)

        if stored_otp != otp_code:
            return Response({'error': 'Código incorrecto'}, status=status.HTTP_400_BAD_REQUEST)

        cache.delete(cache_key)
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': UserSerializer(user).data
        })