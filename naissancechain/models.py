from django.db import models

class ActeNaissance(models.Model):
    numero_enregistrement = models.CharField(max_length=50, unique=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    date_naissance = models.DateField()
    lieu_naissance = models.CharField(max_length=100)
    nom_pere = models.CharField(max_length=100, blank=True)
    nom_mere = models.CharField(max_length=100, blank=True)
    hash_bloc = models.CharField(max_length=100)
    numero_bloc = models.IntegerField()
    date_enregistrement = models.DateTimeField(auto_now_add=True)
    est_verifie = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.numero_enregistrement} — {self.nom} {self.prenom}"

    class Meta:
        verbose_name = "Acte de naissance"
        verbose_name_plural = "Actes de naissance"
        ordering = ['-date_enregistrement']


class LogVerification(models.Model):
    STATUT_CHOICES = [('succes', 'Succès'), ('echec', 'Échec')]
    numero_enregistrement = models.CharField(max_length=50)
    nom_declare = models.CharField(max_length=100, blank=True)
    prenom_declare = models.CharField(max_length=100, blank=True)
    statut = models.CharField(max_length=10, choices=STATUT_CHOICES)
    motif_rejet = models.TextField(blank=True)
    duree_ms = models.FloatField(default=0)
    date_verification = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.numero_enregistrement} — {self.statut}"

    class Meta:
        verbose_name = "Log de vérification"
        ordering = ['-date_verification']
