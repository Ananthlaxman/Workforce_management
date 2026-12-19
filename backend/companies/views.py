from django.db.models import Count
from rest_framework.viewsets import ModelViewSet
from config.permissions import IsSuperuser
from .models import Company
from .serializers import CompanySerializer
class CompanyViewSet(ModelViewSet):
    serializer_class = CompanySerializer
    permission_classes = [IsSuperuser]
    queryset = Company.objects.annotate(employee_count=Count('employees'))
    def get_queryset(self):
        qs = super().get_queryset()
        active = self.request.query_params.get('active')
        if active is not None: qs = qs.filter(is_active=active.lower() == 'true')
        return qs
