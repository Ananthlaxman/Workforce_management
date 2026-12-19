import math
from datetime import timedelta
from django.db import transaction
from django.db.models import Count
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from config.permissions import IsSuperuser
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework.views import APIView
from companies.models import Company
from employees.models import Employee
from .models import Attendance, DutyRecord
from .serializers import AttendanceSerializer

def distance_m(lat1, lon1, lat2, lon2):
    r=6371000; p1=math.radians(float(lat1)); p2=math.radians(float(lat2)); dp=math.radians(float(lat2)-float(lat1)); dl=math.radians(float(lon2)-float(lon1))
    a=math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2*r*math.atan2(math.sqrt(a),math.sqrt(1-a))

def verify_location(company, data):
    lat=data.get('latitude'); lng=data.get('longitude')
    if lat is None or lng is None: raise ValidationError('GPS latitude and longitude are required.')
    try: lat=float(lat); lng=float(lng)
    except (TypeError,ValueError): raise ValidationError('Invalid GPS coordinates.')
    if not (-90<=lat<=90 and -180<=lng<=180): raise ValidationError('GPS coordinates are out of range.')
    distance=distance_m(lat,lng,company.latitude,company.longitude)
    if distance>company.geofence_radius_m: raise ValidationError(f'Outside company geofence. Distance: {int(distance)} m; allowed: {company.geofence_radius_m} m.')
    return lat,lng

class AttendanceViewSet(ModelViewSet):
    serializer_class=AttendanceSerializer; permission_classes=[IsSuperuser]
    queryset=Attendance.objects.select_related('employee','company').prefetch_related('duty_records')
    http_method_names=['get','post','head','options']
    def get_queryset(self):
        qs=super().get_queryset(); company=self.request.query_params.get('company'); date=self.request.query_params.get('date'); employee=self.request.query_params.get('employee')
        if company: qs=qs.filter(company_id=company)
        if date: qs=qs.filter(date=date)
        if employee: qs=qs.filter(employee_id=employee)
        return qs
    def create(self, request, *args, **kwargs):
        raise ValidationError('Create attendance using the punch-in action so GPS can be verified.')
    @action(detail=False,methods=['post'],url_path='punch-in')
    @transaction.atomic
    def punch_in(self,request):
        employee=Employee.objects.select_related('company').filter(pk=request.data.get('employee_id'),is_active=True).first()
        if not employee: raise ValidationError('Active employee not found.')
        company=employee.company; lat,lng=verify_location(company,request.data); today=timezone.localdate()
        record,created=Attendance.objects.get_or_create(employee=employee,date=today,defaults={'company':company})
        if record.punch_in: raise ValidationError('This employee has already punched in today.')
        record.punch_in=timezone.now(); record.punch_in_lat=lat; record.punch_in_lng=lng; record.status=Attendance.Status.PRESENT; record.save()
        return Response(AttendanceSerializer(record).data,status=status.HTTP_201_CREATED)
    @action(detail=True,methods=['post'],url_path='punch-out')
    def punch_out(self,request,pk=None):
        record=self.get_object(); lat,lng=verify_location(record.company,request.data)
        if not record.punch_in: raise ValidationError('Punch in must be recorded first.')
        if record.punch_out: raise ValidationError('Punch out has already been recorded.')
        if record.duty_records.filter(ended_at__isnull=True).exists(): raise ValidationError('Close the active duty/exit event before punching out.')
        record.punch_out=timezone.now(); record.punch_out_lat=lat; record.punch_out_lng=lng; record.save()
        return Response(AttendanceSerializer(record).data)
    @action(detail=True,methods=['post'],url_path='duty-event')
    def duty_event(self,request,pk=None):
        record=self.get_object(); lat,lng=verify_location(record.company,request.data)
        if record.punch_out: raise ValidationError('Attendance is already closed.')
        event=request.data.get('event')
        active=record.duty_records.filter(ended_at__isnull=True).first()
        if event in ('ON_DUTY_START','OUT_START'):
            if active: raise ValidationError('Close the active event before starting another.')
            kind=DutyRecord.Kind.ON_DUTY if event=='ON_DUTY_START' else DutyRecord.Kind.OUT
            obj=DutyRecord.objects.create(attendance=record,kind=kind,reason=request.data.get('reason',''),start_lat=lat,start_lng=lng)
        elif event in ('ON_DUTY_END','OUT_END'):
            expected=DutyRecord.Kind.ON_DUTY if event=='ON_DUTY_END' else DutyRecord.Kind.OUT
            if not active or active.kind!=expected: raise ValidationError('No matching active event to close.')
            active.ended_at=timezone.now(); active.end_lat=lat; active.end_lng=lng; active.save(); obj=active
        else: raise ValidationError('event must be ON_DUTY_START, ON_DUTY_END, OUT_START or OUT_END.')
        return Response({'event':DutyRecordSerializer(obj).data,'attendance':AttendanceSerializer(record).data})

class DashboardView(APIView):
    permission_classes=[IsSuperuser]
    def get(self,request):
        today=timezone.localdate(); records=Attendance.objects.filter(date=today)
        companies=Company.objects.filter(is_active=True).count(); employees=Employee.objects.filter(is_active=True).count()
        present=records.filter(status='Present').count(); completed=records.filter(punch_out__isnull=False).count()
        working=records.filter(punch_in__isnull=False,punch_out__isnull=True).count()
        late=0
        for r in records.select_related('company'):
            if r.punch_in and timezone.localtime(r.punch_in).time()>r.company.working_start: late+=1
        recent=AttendanceSerializer(records.order_by('-punch_in')[:8],many=True).data
        return Response({'date':str(today),'total_companies':companies,'total_employees':employees,'present_today':present,'absent_today':max(0,employees-present),'currently_working':working,'completed_today':completed,'late_arrivals':late,'recent_activity':recent})
