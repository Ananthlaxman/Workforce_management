from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AttendanceViewSet, DashboardView
router=DefaultRouter(); router.register('',AttendanceViewSet,basename='attendance')
urlpatterns=[path('dashboard/',DashboardView.as_view()),*router.urls]
