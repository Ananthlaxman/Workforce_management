from django.contrib import admin
from .models import Attendance,DutyRecord
class DutyInline(admin.TabularInline): model=DutyRecord; extra=0
@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin): list_display=('employee','company','date','punch_in','punch_out','status'); list_filter=('company','date','status'); inlines=[DutyInline]
