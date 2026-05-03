import hashlib
import time
import random
from .models import ActeNaissance, LogVerification


def verifier_identite(numero_enregistrement, nom, prenom):
    """
    Simule la vérification croisée avec NaissanceChain (SC2).
    Retourne (succes: bool, acte: ActeNaissance|None, motif: str, duree_ms: float)
    """
    debut = time.time()

    try:
        acte = ActeNaissance.objects.get(numero_enregistrement=numero_enregistrement)
    except ActeNaissance.DoesNotExist:
        duree = (time.time() - debut) * 1000
        _log(numero_enregistrement, nom, prenom, 'echec', 'ERR_NOT_FOUND: Numéro introuvable dans NaissanceChain', duree)
        return False, None, 'Numéro d\'enregistrement introuvable dans NaissanceChain.', duree

    nom_ok = nom.strip().lower() == acte.nom.strip().lower()
    prenom_ok = prenom.strip().lower() == acte.prenom.strip().lower()

    duree = (time.time() - debut) * 1000

    if not nom_ok:
        _log(numero_enregistrement, nom, prenom, 'echec', f'ERR_NOM_MISMATCH: "{nom}" ≠ "{acte.nom}"', duree)
        return False, acte, f'Le nom "{nom}" ne correspond pas au registre NaissanceChain.', duree

    if not prenom_ok:
        _log(numero_enregistrement, nom, prenom, 'echec', f'ERR_PRENOM_MISMATCH: "{prenom}" ≠ "{acte.prenom}"', duree)
        return False, acte, f'Le prénom "{prenom}" ne correspond pas au registre NaissanceChain.', duree

    _log(numero_enregistrement, nom, prenom, 'succes', '', duree)
    return True, acte, '', duree


def _log(numero, nom, prenom, statut, motif, duree):
    LogVerification.objects.create(
        numero_enregistrement=numero,
        nom_declare=nom,
        prenom_declare=prenom,
        statut=statut,
        motif_rejet=motif,
        duree_ms=duree,
    )
