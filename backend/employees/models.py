from django.db import models
from companies.models import Company
class Employee(models.Model):
    class Gender(models.TextChoices): MALE='Male','Male'; FEMALE='Female','Female'; OTHER='Other','Other'
    employee_id = models.CharField(max_length=40, unique=True)
    full_name = models.CharField(max_length=180)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    gender = models.CharField(max_length=10, choices=Gender.choices, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    company = models.ForeignKey(Company, on_delete=models.PROTECT, related_name='employees')
    department = models.CharField(max_length=100, blank=True)
    designation = models.CharField(max_length=100, blank=True)
    joining_date = models.DateField()
    address = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['full_name']
    def __str__(self): return f'{self.employee_id} - {self.full_name}'
