from django.contrib import admin
from .models import Demande

@admin.register(Demande)
class DemandeAdmin(admin.ModelAdmin):
    list_display = ['reference','nom','prenom','type_document','statut','date_soumission']
    list_filter = ['statut','type_document']
    search_fields = ['reference','nom','prenom']
