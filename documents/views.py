from django.shortcuts import render, get_object_or_404
from .models import DocumentCertifie


def liste_documents(request):
    docs = DocumentCertifie.objects.all()[:20]
    return render(request, 'documents/liste.html', {'docs': docs})


def detail_document(request, reference):
    doc = get_object_or_404(DocumentCertifie, reference=reference)
    return render(request, 'documents/detail.html', {'doc': doc})


def verifier_document(request, reference):
    doc = DocumentCertifie.objects.filter(reference=reference).first()
    if doc:
        return render(request, 'documents/verifier.html', {'doc': doc, 'valide': True})
    return render(request, 'documents/verifier.html', {'doc': None, 'valide': False, 'reference': reference})
