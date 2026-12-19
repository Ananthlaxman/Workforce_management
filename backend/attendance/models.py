from django.db import models
from django.utils import timezone
from employees.models import Employee
from companies.models import Company

class Attendance(models.Model):
    class Status(models.TextChoices): PRESENT='Present','Present'; ABSENT='Absent','Absent'; LEAVE='Leave','Leave'; HOLIDAY='Holiday','Holiday'
    employee=models.ForeignKey(Employee,on_delete=models.PROTECT,related_name='attendance_records')
    company=models.ForeignKey(Company,on_delete=models.PROTECT,related_name='attendance_records')
    date=models.DateField(default=timezone.localdate)
    punch_in=models.DateTimeField(null=True,blank=True)
    punch_out=models.DateTimeField(null=True,blank=True)
    punch_in_lat=models.DecimalField(max_digits=10,decimal_places=7,null=True,blank=True)
    punch_in_lng=models.DecimalField(max_digits=10,decimal_places=7,null=True,blank=True)
    punch_out_lat=models.DecimalField(max_digits=10,decimal_places=7,null=True,blank=True)
    punch_out_lng=models.DecimalField(max_digits=10,decimal_places=7,null=True,blank=True)
    status=models.CharField(max_length=12,choices=Status.choices,default=Status.PRESENT)
    notes=models.TextField(blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering=['-date','employee__full_name']; constraints=[models.UniqueConstraint(fields=['employee','date'],name='unique_employee_attendance_per_day')]
    @property
    def worked_minutes(self):
        if not self.punch_in or not self.punch_out: return 0
        minutes=int((self.punch_out-self.punch_in).total_seconds()//60)
        duty_minutes=sum(int((d.ended_at-d.started_at).total_seconds()//60) for d in self.duty_records.filter(kind='OUT',ended_at__isnull=False))
        return max(0,minutes-duty_minutes)

class DutyRecord(models.Model):
    class Kind(models.TextChoices): ON_DUTY='ON_DUTY','On duty'; OUT='OUT','Temporary out'
    attendance=models.ForeignKey(Attendance,on_delete=models.CASCADE,related_name='duty_records')
    kind=models.CharField(max_length=10,choices=Kind.choices)
    started_at=models.DateTimeField(default=timezone.now)
    ended_at=models.DateTimeField(null=True,blank=True)
    reason=models.CharField(max_length=255,blank=True)
    start_lat=models.DecimalField(max_digits=10,decimal_places=7,null=True,blank=True)
    start_lng=models.DecimalField(max_digits=10,decimal_places=7,null=True,blank=True)
    end_lat=models.DecimalField(max_digits=10,decimal_places=7,null=True,blank=True)
    end_lng=models.DecimalField(max_digits=10,decimal_places=7,null=True,blank=True)
    class Meta: ordering=['started_at']
