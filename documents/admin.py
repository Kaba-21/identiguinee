from django.contrib import admin
from .models import DocumentCertifie

@admin.register(DocumentCertifie)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ['reference','demande','date_delivrance','numero_bloc','est_valide']
    search_fields = ['reference']
