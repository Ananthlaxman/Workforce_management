from rest_framework.viewsets import ModelViewSet
from config.permissions import IsSuperuser
from .models import Employee
from .serializers import EmployeeSerializer
class EmployeeViewSet(ModelViewSet):
    serializer_class=EmployeeSerializer; permission_classes=[IsSuperuser]
    queryset=Employee.objects.select_related('company').all()
    def get_queryset(self):
        qs=super().get_queryset(); company=self.request.query_params.get('company'); active=self.request.query_params.get('active')
        if company: qs=qs.filter(company_id=company)
        if active is not None: qs=qs.filter(is_active=active.lower()=='true')
        return qs
