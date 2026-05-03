from django.shortcuts import render
from django.http import JsonResponse
from .models import ActeNaissance, LogVerification
from .services import verifier_identite


def registre(request):
    actes = ActeNaissance.objects.all()
    logs = LogVerification.objects.all()[:20]
    stats = {
        'total': ActeNaissance.objects.count(),
        'verifications': LogVerification.objects.count(),
        'succes': LogVerification.objects.filter(statut='succes').count(),
        'echecs': LogVerification.objects.filter(statut='echec').count(),
    }
    return render(request, 'naissancechain/registre.html', {
        'actes': actes, 'logs': logs, 'stats': stats})


def verifier_ajax(request):
    if request.method == 'POST':
        import json
        data = json.loads(request.body)
        numreg = data.get('numero_enregistrement', '')
        nom = data.get('nom', '')
        prenom = data.get('prenom', '')
        succes, acte, motif, duree = verifier_identite(numreg, nom, prenom)
        result = {
            'succes': succes,
            'duree_ms': round(duree, 2),
            'motif': motif,
        }
        if acte:
            result['acte'] = {
                'nom': acte.nom,
                'prenom': acte.prenom,
                'date_naissance': str(acte.date_naissance),
                'lieu_naissance': acte.lieu_naissance,
                'hash_bloc': acte.hash_bloc,
                'numero_bloc': acte.numero_bloc,
            }
        return JsonResponse(result)
    return JsonResponse({'error': 'Méthode non autorisée'}, status=405)
