import hashlib
import random
import qrcode
import io
import os
from datetime import date, timedelta
from django.core.files.base import ContentFile
from django.conf import settings
from django.utils import timezone
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from .models import DocumentCertifie
from portail.models import Demande


def generer_document(demande: Demande, acte) -> DocumentCertifie:
    """Génère un document certifié via SC3 (simulation blockchain)."""

    # 1. Hash SHA-256 du contenu
    payload = f"{demande.nom}|{demande.prenom}|{demande.date_naissance}|{demande.lieu_naissance}|{demande.numero_enregistrement}|{demande.reference}|{timezone.now().isoformat()}"
    hash_sha256 = "0x" + hashlib.sha256(payload.encode()).hexdigest()

    # 2. Signature SC3
    sig_payload = f"sc3_{hash_sha256}_{demande.reference}"
    signature_sc3 = "0xsc3_" + hashlib.md5(sig_payload.encode()).hexdigest()

    # 3. Numéro de bloc simulé
    numero_bloc = random.randint(9000, 12000)

    # 4. Date d'expiration (10 ans)
    date_exp = date.today() + timedelta(days=3650)

    # 5. Créer l'objet DocumentCertifie
    doc = DocumentCertifie(
        demande=demande,
        reference=demande.reference,
        hash_sha256=hash_sha256,
        signature_sc3=signature_sc3,
        numero_bloc=numero_bloc,
        date_expiration=date_exp,
    )
    doc.save()

    # 6. Générer le QR code
    qr_data = f"https://identiguinee.gov.gn/verify?ref={demande.reference}&hash={hash_sha256[:16]}"
    qr_img = qrcode.QRCode(version=2, box_size=6, border=2)
    qr_img.add_data(qr_data)
    qr_img.make(fit=True)
    qr_pil = qr_img.make_image(fill_color="#042C53", back_color="white")
    buffer = io.BytesIO()
    qr_pil.save(buffer, format='PNG')
    doc.qr_code.save(f"qr_{demande.reference}.png", ContentFile(buffer.getvalue()), save=True)

    # 7. Générer le PDF
    pdf_buffer = io.BytesIO()
    _generer_pdf(pdf_buffer, demande, doc)
    doc.fichier_pdf.save(f"doc_{demande.reference}.pdf", ContentFile(pdf_buffer.getvalue()), save=True)

    return doc


def _generer_pdf(buffer, demande, doc):
    """Génère le PDF du document certifié avec ReportLab."""
    TYPE_LABELS = {
        'cni': "CARTE NATIONALE D'IDENTITÉ",
        'passeport': "PASSEPORT BIOMÉTRIQUE",
        'naissance': "ACTE DE NAISSANCE",
        'livret': "LIVRET DE FAMILLE",
        'nationalite': "CERTIFICAT DE NATIONALITÉ",
    }

    pdf = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=1.5*cm, bottomMargin=1.5*cm)

    navy = colors.HexColor('#042C53')
    sky = colors.HexColor('#185FA5')
    green = colors.HexColor('#1B7A5A')
    light_blue = colors.HexColor('#D6E8FA')
    light_green = colors.HexColor('#D4EFE5')
    gold = colors.HexColor('#B8962E')

    styles = getSampleStyleSheet()
    story = []

    # ── En-tête ──
    title_style = ParagraphStyle('title', fontName='Helvetica-Bold', fontSize=18,
                                  textColor=navy, alignment=TA_CENTER, spaceAfter=4)
    sub_style = ParagraphStyle('sub', fontName='Helvetica', fontSize=10,
                                textColor=sky, alignment=TA_CENTER, spaceAfter=2)
    small_style = ParagraphStyle('small', fontName='Helvetica', fontSize=8,
                                  textColor=colors.HexColor('#5A6478'), alignment=TA_CENTER)
    mono_style = ParagraphStyle('mono', fontName='Courier', fontSize=8,
                                 textColor=sky, alignment=TA_LEFT)
    label_style = ParagraphStyle('label', fontName='Helvetica-Bold', fontSize=7,
                                  textColor=colors.HexColor('#9AA3B2'))
    val_style = ParagraphStyle('val', fontName='Helvetica-Bold', fontSize=12,
                                textColor=navy)

    story.append(Paragraph("République de Guinée", sub_style))
    story.append(Paragraph(TYPE_LABELS.get(demande.type_document, 'DOCUMENT OFFICIEL'), title_style))
    story.append(Paragraph("Ministère de l'Administration du Territoire — IdentiGuinée", small_style))
    story.append(Spacer(1, 0.4*cm))

    # Barre de référence
    ref_data = [[
        Paragraph(f"Référence : <b>{doc.reference}</b>", ParagraphStyle('ref', fontName='Courier-Bold', fontSize=9, textColor=colors.white)),
        Paragraph(f"Bloc #{doc.numero_bloc} | NaissanceChain", ParagraphStyle('ref2', fontName='Courier', fontSize=8, textColor=colors.HexColor('#7EC8F4'), alignment=2)),
    ]]
    ref_table = Table(ref_data, colWidths=[9*cm, 8*cm])
    ref_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), navy),
        ('PADDING', (0,0), (-1,-1), 8),
        ('ROUNDEDCORNERS', [4]),
    ]))
    story.append(ref_table)
    story.append(Spacer(1, 0.5*cm))

    # Informations du titulaire
    story.append(Paragraph("INFORMATIONS DU TITULAIRE", ParagraphStyle(
        'section', fontName='Helvetica-Bold', fontSize=8,
        textColor=sky, spaceBefore=4, spaceAfter=6)))

    info_data = [
        [Paragraph("NOM DE FAMILLE", label_style), Paragraph("PRÉNOM(S)", label_style)],
        [Paragraph(demande.nom.upper(), val_style), Paragraph(demande.prenom, val_style)],
        [Paragraph("DATE DE NAISSANCE", label_style), Paragraph("LIEU DE NAISSANCE", label_style)],
        [Paragraph(demande.date_naissance.strftime('%d %B %Y'), val_style), Paragraph(demande.lieu_naissance, val_style)],
    ]
    if demande.nom_pere or demande.nom_mere:
        info_data += [
            [Paragraph("NOM DU PÈRE", label_style), Paragraph("NOM DE LA MÈRE", label_style)],
            [Paragraph(demande.nom_pere or '—', val_style), Paragraph(demande.nom_mere or '—', val_style)],
        ]

    info_table = Table(info_data, colWidths=[8.5*cm, 8.5*cm])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.white),
        ('BACKGROUND', (0,1), (-1,1), light_blue),
        ('BACKGROUND', (0,3), (-1,3), light_blue),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#DDE1EA')),
        ('PADDING', (0,0), (-1,-1), 8),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 0.5*cm))

    # N° enregistrement
    nr_data = [[
        Paragraph("N° ENREGISTREMENT NAISSANCE", label_style),
        Paragraph(demande.numero_enregistrement, ParagraphStyle('nr', fontName='Courier-Bold', fontSize=10, textColor=sky)),
    ]]
    nr_table = Table(nr_data, colWidths=[7*cm, 10*cm])
    nr_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F0F6FF')),
        ('BOX', (0,0), (-1,-1), 1, sky),
        ('PADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(nr_table)
    story.append(Spacer(1, 0.6*cm))

    # Ligne décorative
    story.append(Paragraph("✦ Document certifié blockchain — IdentiGuinée ✦", ParagraphStyle(
        'ornament', fontName='Helvetica', fontSize=8, textColor=gold, alignment=TA_CENTER, spaceAfter=10)))

    # QR code + certif
    qr_path = os.path.join(settings.MEDIA_ROOT, doc.qr_code.name)

    certif_text = (
        "<b>Ce document est certifié par le Smart Contract SC3 d'IdentiGuinée.</b> "
        "Il a été généré automatiquement après vérification croisée avec NaissanceChain, "
        "le registre officiel de naissances sur blockchain. "
        "Toute falsification est détectable instantanément par scan du QR code."
    )

    if os.path.exists(qr_path):
        qr_img_rl = Image(qr_path, width=3*cm, height=3*cm)
        bottom_data = [[
            qr_img_rl,
            Paragraph(certif_text, ParagraphStyle('certif', fontName='Helvetica', fontSize=8,
                                                   textColor=green, leading=12)),
        ]]
    else:
        bottom_data = [[
            Paragraph("[QR]", mono_style),
            Paragraph(certif_text, ParagraphStyle('certif', fontName='Helvetica', fontSize=8,
                                                   textColor=green, leading=12)),
        ]]

    bottom_table = Table(bottom_data, colWidths=[3.5*cm, 13.5*cm])
    bottom_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), light_green),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#9FE1CB')),
        ('PADDING', (0,0), (-1,-1), 10),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(bottom_table)
    story.append(Spacer(1, 0.5*cm))

    # Hash
    hash_data = [
        [Paragraph("HASH SHA-256", label_style), Paragraph("SIGNATURE SC3", label_style)],
        [Paragraph(doc.hash_sha256[:42] + "...", ParagraphStyle('h', fontName='Courier', fontSize=7, textColor=sky)),
         Paragraph(doc.signature_sc3[:42] + "...", ParagraphStyle('h', fontName='Courier', fontSize=7, textColor=sky))],
    ]
    hash_table = Table(hash_data, colWidths=[8.5*cm, 8.5*cm])
    hash_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#EFF1F5')),
        ('BACKGROUND', (0,1), (-1,1), colors.white),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#DDE1EA')),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(hash_table)
    story.append(Spacer(1, 0.4*cm))

    # Footer validité
    validite_text = f"Valide jusqu'au {doc.date_expiration.strftime('%d/%m/%Y')} | Délivré le {doc.date_delivrance.strftime('%d/%m/%Y à %H:%M')} | Bloc #{doc.numero_bloc}"
    story.append(Paragraph(validite_text, ParagraphStyle(
        'footer', fontName='Helvetica', fontSize=7,
        textColor=colors.HexColor('#9AA3B2'), alignment=TA_CENTER)))

    pdf.build(story)
