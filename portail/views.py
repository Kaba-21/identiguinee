from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, FileResponse
from django.utils import timezone
import time, json
from .models import Demande
from naissancechain.services import verifier_identite
from naissancechain.models import ActeNaissance
from documents.services import generer_document
from documents.models import DocumentCertifie


def accueil(request):
    stats = {
        'total_demandes': Demande.objects.count(),
        'total_delivres': Demande.objects.filter(statut='delivre').count(),
        'total_rejetes': Demande.objects.filter(statut='rejete').count(),
    }
    return render(request, 'portail/accueil.html', {'stats': stats})


def nouvelle_demande(request):
    if request.method == 'POST':
        data = request.POST
        demande = Demande.objects.create(
            type_document=data.get('type_document', 'cni'),
            nom=data.get('nom', '').strip(),
            prenom=data.get('prenom', '').strip(),
            date_naissance=data.get('date_naissance'),
            lieu_naissance=data.get('lieu_naissance', '').strip(),
            nom_pere=data.get('nom_pere', '').strip(),
            nom_mere=data.get('nom_mere', '').strip(),
            numero_enregistrement=data.get('numero_enregistrement', '').strip(),
            telephone=data.get('telephone', '').strip(),
            statut='verification',
        )
        return redirect('traitement', reference=demande.reference)
    test_actes = ActeNaissance.objects.all()[:6]
    return render(request, 'portail/nouvelle_demande.html', {'test_actes': test_actes})


def traitement(request, reference):
    demande = get_object_or_404(Demande, reference=reference)
    return render(request, 'portail/traitement.html', {'demande': demande})


def traitement_ajax(request, reference):
    demande = get_object_or_404(Demande, reference=reference)
    if demande.statut in ['delivre', 'rejete']:
        if demande.statut == 'delivre':
            doc = DocumentCertifie.objects.filter(demande=demande).first()
            return JsonResponse({'statut': 'delivre', 'reference': demande.reference,
                                 'duree': demande.duree_traitement_sec,
                                 'doc_url': doc.fichier_pdf.url if doc and doc.fichier_pdf else ''})
        return JsonResponse({'statut': 'rejete', 'motif': demande.motif_rejet})

    debut = time.time()
    succes, acte, motif, duree_ms = verifier_identite(
        demande.numero_enregistrement, demande.nom, demande.prenom)

    if not succes:
        demande.statut = 'rejete'
        demande.motif_rejet = motif
        demande.date_traitement = timezone.now()
        demande.duree_traitement_sec = round(time.time() - debut, 2)
        demande.save()
        return JsonResponse({'statut': 'rejete', 'motif': motif})

    doc = generer_document(demande, acte)
    demande.statut = 'delivre'
    demande.date_traitement = timezone.now()
    demande.duree_traitement_sec = round(time.time() - debut, 2)
    demande.save()

    return JsonResponse({
        'statut': 'delivre',
        'reference': demande.reference,
        'duree': demande.duree_traitement_sec,
        'doc_url': doc.fichier_pdf.url if doc.fichier_pdf else '',
        'hash': doc.hash_sha256[:24] + '...',
    })


def suivi(request):
    demandes = Demande.objects.all()[:20]
    return render(request, 'portail/suivi.html', {'demandes': demandes})


def detail_demande(request, reference):
    demande = get_object_or_404(Demande, reference=reference)
    doc = DocumentCertifie.objects.filter(demande=demande).first()
    return render(request, 'portail/detail.html', {'demande': demande, 'doc': doc})


def telecharger_document(request, reference):
    doc = get_object_or_404(DocumentCertifie, reference=reference)
    response = FileResponse(doc.fichier_pdf.open('rb'), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="IdentiGuinee_{reference}.pdf"'
    return response
