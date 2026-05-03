from django.db import models
from portail.models import Demande

class DocumentCertifie(models.Model):
    demande = models.OneToOneField(Demande, on_delete=models.CASCADE, related_name='document')
    reference = models.CharField(max_length=30, unique=True)
    hash_sha256 = models.CharField(max_length=200)
    signature_sc3 = models.CharField(max_length=200)
    numero_bloc = models.IntegerField()
    qr_code = models.ImageField(upload_to='qrcodes/', blank=True)
    fichier_pdf = models.FileField(upload_to='documents/', blank=True)
    date_delivrance = models.DateTimeField(auto_now_add=True)
    date_expiration = models.DateField()
    est_valide = models.BooleanField(default=True)

    def __str__(self):
        return f"Doc {self.reference} — {self.demande.nom}"

    class Meta:
        verbose_name = "Document certifié"
        ordering = ['-date_delivrance']
