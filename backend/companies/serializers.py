from rest_framework import serializers
from .models import Company
class CompanySerializer(serializers.ModelSerializer):
    employee_count = serializers.IntegerField(read_only=True, default=0)
    class Meta:
        model = Company
        fields = '__all__'
        read_only_fields = ('created_at','updated_at')
