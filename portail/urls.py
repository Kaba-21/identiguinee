from django.urls import path
from . import views

urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('demande/', views.nouvelle_demande, name='nouvelle_demande'),
    path('traitement/<str:reference>/', views.traitement, name='traitement'),
    path('traitement/<str:reference>/ajax/', views.traitement_ajax, name='traitement_ajax'),
    path('suivi/', views.suivi, name='suivi'),
    path('demande/<str:reference>/', views.detail_demande, name='detail_demande'),
    path('telecharger/<str:reference>/', views.telecharger_document, name='telecharger'),
]
