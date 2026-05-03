from django.urls import path
from . import views

urlpatterns = [
    path('', views.liste_documents, name='documents'),
    path('<str:reference>/', views.detail_document, name='detail_document'),
    path('<str:reference>/verifier/', views.verifier_document, name='verifier_document'),
]
