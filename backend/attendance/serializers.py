from rest_framework import serializers
from .models import Attendance, DutyRecord
class DutyRecordSerializer(serializers.ModelSerializer):
    class Meta: model=DutyRecord; fields='__all__'
class AttendanceSerializer(serializers.ModelSerializer):
    employee_name=serializers.CharField(source='employee.full_name',read_only=True)
    employee_code=serializers.CharField(source='employee.employee_id',read_only=True)
    company_name=serializers.CharField(source='company.name',read_only=True)
    worked_minutes=serializers.IntegerField(read_only=True)
    duty_records=DutyRecordSerializer(many=True,read_only=True)
    class Meta: model=Attendance; fields='__all__'
