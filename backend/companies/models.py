from django.db import models

class Company(models.Model):
    name = models.CharField(max_length=180, unique=True)
    address = models.TextField(blank=True)
    working_start = models.TimeField()
    working_end = models.TimeField()
    lunch_start = models.TimeField(null=True, blank=True)
    lunch_end = models.TimeField(null=True, blank=True)
    working_days = models.JSONField(default=list, help_text='Example: ["Mon", "Tue", "Wed", "Thu", "Fri"]')
    latitude = models.DecimalField(max_digits=10, decimal_places=7)
    longitude = models.DecimalField(max_digits=10, decimal_places=7)
    geofence_radius_m = models.PositiveIntegerField(default=150, help_text='Allowed distance from company location in metres')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta: ordering = ['name']
    def __str__(self): return self.name
