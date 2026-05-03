from django.db import models
import uuid

TYPE_DOC_CHOICES = [
    ('cni', "Carte Nationale d'Identité"),
    ('passeport', 'Passeport Biométrique'),
    ('naissance', 'Acte de Naissance'),
    ('livret', 'Livret de Famille'),
    ('nationalite', 'Certificat de Nationalité'),
]

STATUT_CHOICES = [
    ('en_attente', 'En attente'),
    ('verification', 'Vérification en cours'),
    ('approuve', 'Approuvé'),
    ('delivre', 'Délivré'),
    ('rejete', 'Rejeté'),
]

class Demande(models.Model):
    reference = models.CharField(max_length=30, unique=True, editable=False)
    type_document = models.CharField(max_length=20, choices=TYPE_DOC_CHOICES)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    date_naissance = models.DateField()
    lieu_naissance = models.CharField(max_length=100)
    nom_pere = models.CharField(max_length=100, blank=True)
    nom_mere = models.CharField(max_length=100, blank=True)
    numero_enregistrement = models.CharField(max_length=50)
    telephone = models.CharField(max_length=20, blank=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    motif_rejet = models.TextField(blank=True)
    date_soumission = models.DateTimeField(auto_now_add=True)
    date_traitement = models.DateTimeField(null=True, blank=True)
    duree_traitement_sec = models.FloatField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.reference:
            import random
            self.reference = f"GN-2026-{random.randint(10000,99999)}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.reference} — {self.nom} {self.prenom}"

    class Meta:
        verbose_name = "Demande"
        ordering = ['-date_soumission']
