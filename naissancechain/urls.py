from django.urls import path
from . import views

urlpatterns = [
    path('', views.registre, name='naissancechain'),
    path('verifier/', views.verifier_ajax, name='naissancechain_verifier'),
]
