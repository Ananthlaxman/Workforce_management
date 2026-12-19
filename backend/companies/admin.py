from django.contrib import admin
from .models import Company
@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin): list_display=('name','working_start','working_end','is_active'); search_fields=('name',)
