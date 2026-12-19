from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

class HealthView(APIView):
    permission_classes = [AllowAny]
    def get(self, request): return Response({'status':'ok','service':'Workforce Management API'})

urlpatterns = [
 path('admin/', admin.site.urls), path('api/health/', HealthView.as_view()),
 path('api/auth/login/', TokenObtainPairView.as_view()), path('api/auth/refresh/', TokenRefreshView.as_view()),
 path('api/companies/', include('companies.urls')), path('api/employees/', include('employees.urls')),
 path('api/attendance/', include('attendance.urls')),
]
