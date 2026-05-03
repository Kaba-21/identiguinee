from django.contrib import admin
from .models import ActeNaissance, LogVerification

@admin.register(ActeNaissance)
class ActeNaissanceAdmin(admin.ModelAdmin):
    list_display = ['numero_enregistrement','nom','prenom','date_naissance','lieu_naissance','est_verifie']
    search_fields = ['numero_enregistrement','nom','prenom']

@admin.register(LogVerification)
class LogVerificationAdmin(admin.ModelAdmin):
    list_display = ['numero_enregistrement','nom_declare','statut','duree_ms','date_verification']
    list_filter = ['statut']
