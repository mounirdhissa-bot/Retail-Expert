"""Export d'une fiche d'audit enregistrée en PDF (A4 paysage)."""

import io
import os
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

import ui
from rubriques import RUBRIQUES

MARINE = colors.HexColor(ui.MARINE)
GRIS_LIGNE = colors.HexColor("#E2E8F0")
FOND_ENTETE = colors.HexColor("#F1F5F9")
COULEURS_EVAL = {"C": ui.VERT, "PC": ui.ORANGE, "NC": ui.ROUGE, "NA": ui.GRIS}

styles = getSampleStyleSheet()
NORMAL = ParagraphStyle("normal", parent=styles["Normal"], fontName="Helvetica", fontSize=8.5, leading=10.5)
PETIT = ParagraphStyle("petit", parent=NORMAL, fontSize=7.5, leading=9)
GRAS = ParagraphStyle("gras", parent=NORMAL, fontName="Helvetica-Bold")
TITRE = ParagraphStyle("titre", parent=NORMAL, fontName="Helvetica-Bold", fontSize=18, leading=22, textColor=colors.white)
SOUS_TITRE = ParagraphStyle("sous_titre", parent=NORMAL, fontSize=10, leading=13, textColor=colors.white)
SECTION = ParagraphStyle("section", parent=NORMAL, fontName="Helvetica-Bold", fontSize=11.5, leading=14,
                         textColor=MARINE, spaceBefore=10, spaceAfter=5)
KPI_LIB = ParagraphStyle("kpi_lib", parent=PETIT, alignment=TA_CENTER, textColor=colors.HexColor("#64748B"))
KPI_VAL = ParagraphStyle("kpi_val", parent=NORMAL, fontName="Helvetica-Bold", fontSize=13, leading=16, alignment=TA_CENTER)


def p(texte, style=NORMAL):
    return Paragraph(escape(str(texte if texte not in (None, "") else "")), style)


def p_couleur(texte, couleur, style=GRAS):
    return Paragraph(f'<font color="{couleur}">{escape(str(texte))}</font>', style)


def score_txt(score):
    return "–" if score is None else f"{score:.0f} %"


def tableau(donnees, largeurs, entete=True):
    t = Table(donnees, colWidths=largeurs, repeatRows=1 if entete else 0)
    style = [("GRID", (0, 0), (-1, -1), 0.4, GRIS_LIGNE), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
             ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if entete:
        style += [("BACKGROUND", (0, 0), (-1, 0), FOND_ENTETE)]
    t.setStyle(TableStyle(style))
    return t


def generer_pdf(a, reps):
    """a : ligne de la table audits ; reps : lignes de audit_reponses. Retourne le PDF en octets."""
    rub = RUBRIQUES.get(a["rubrique"], {"titre": a["rubrique"], "couleur": ui.MARINE})
    couleur = colors.HexColor(rub["couleur"])
    tampon = io.BytesIO()
    doc = SimpleDocTemplate(tampon, pagesize=landscape(A4), leftMargin=12 * mm, rightMargin=12 * mm,
                            topMargin=10 * mm, bottomMargin=12 * mm,
                            title=f"{rub['titre']} - fiche n°{a['id']}", author="Retail Expert")
    largeur = doc.width
    elements = []

    # Bandeau : titre à gauche, logos à droite
    personne = f" · personne auditée : {a['personne_auditee']}" if a["personne_auditee"] else ""
    texte = [p(f"{rub['titre']} · fiche n°{a['id']}", TITRE),
             p(f"{a['magasin']} · auditeur : {a['auditeur']}{personne} · {a['date_audit']}", SOUS_TITRE)]
    logos = [Image(os.path.join(ui.DOSSIER_ASSETS, f), 20 * mm, 20 * mm) for f, _nom in ui.LOGOS]
    bandeau = Table([[texte, logos[0], logos[1]]], colWidths=[largeur - 48 * mm, 24 * mm, 24 * mm])
    bandeau.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), couleur), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                                 ("LEFTPADDING", (0, 0), (0, 0), 10), ("TOPPADDING", (0, 0), (-1, -1), 6),
                                 ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    elements += [bandeau, Spacer(1, 6)]

    # Indicateurs
    kpis = [
        ("Score global", p_couleur(score_txt(a["score"]), ui.couleur_score(a["score"]), KPI_VAL)),
        ("Résultat", p_couleur(a["resultat"] or "–", ui.couleur_resultat(a["resultat"]),
                               ParagraphStyle("res", parent=KPI_VAL, fontSize=10, leading=12))),
        ("Points obtenus / max", p(f"{a['points_obtenus']} / {a['points_max']}", KPI_VAL)),
        ("Évalués / total", p(f"{a['nb_evalues']} / {a['nb_points_total']}", KPI_VAL)),
        ("C · PC · NC · NA", p(f"{a['nb_c']} · {a['nb_pc']} · {a['nb_nc']} · {a['nb_na']}", KPI_VAL)),
        ("NC critiques", p_couleur(a["nb_nc_critiques"], ui.ROUGE if a["nb_nc_critiques"] else "#0F172A", KPI_VAL)),
    ]
    t = Table([[p(l, KPI_LIB) for l, _v in kpis], [v for _l, v in kpis]], colWidths=[largeur / 6] * 6)
    t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.4, GRIS_LIGNE), ("INNERGRID", (0, 0), (-1, -1), 0.4, GRIS_LIGNE),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("BACKGROUND", (0, 0), (-1, 0), FOND_ENTETE)]))
    elements.append(t)

    # Score par aspect
    aspects = {}
    for r in reps:
        d = aspects.setdefault(r["aspect"], [0, 0, 0])
        d[0] += r["points"] or 0
        d[1] += r["points_max"] or 0
        d[2] += r["evaluation"] == "NC"
    lignes = [[p(x, GRAS) for x in ("Aspect", "Points", "Max", "NC", "Score")]]
    for asp, (pts, mx, nc) in aspects.items():
        sc = round(100 * pts / mx, 1) if mx else None
        lignes.append([p(asp), p(pts), p(mx), p(nc), p_couleur(score_txt(sc), ui.couleur_score(sc))])
    elements += [p("Score par aspect", SECTION), tableau(lignes, [largeur * x for x in (.52, .12, .12, .12, .12)])]

    # Plan d'action
    plan = [r for r in reps if r["evaluation"] in ("NC", "PC")]
    if plan:
        lignes = [[p(x, GRAS) for x in ("Critère", "Éval.", "Observations", "Action corrective", "Responsable", "Délai")]]
        for r in plan:
            lignes.append([p(r["critere"]), p_couleur(r["evaluation"], COULEURS_EVAL[r["evaluation"]]),
                           p(r["observations"]), p(r["action_corrective"]), p(r["responsable"]), p(r["delai"])])
        elements += [p("Plan d'action", SECTION),
                     tableau(lignes, [largeur * x for x in (.34, .06, .2, .2, .11, .09)])]

    # Détail des critères
    lignes = [[p(x, GRAS) for x in ("N°", "Aspect / zone", "Critère", "Éval.", "Points", "Observations",
                                     "Action corrective", "Resp.", "Délai")]]
    for n, r in enumerate(reps, 1):
        ev = r["evaluation"]
        critere = escape(r["critere"]) + (' <font color="#DC2626"><b>(critique)</b></font>' if r["point_critique"] else "")
        lignes.append([p(n), p(f"{r['aspect']} / {r['zone']}", PETIT), Paragraph(critere, NORMAL),
                       p_couleur(ev, COULEURS_EVAL[ev]) if ev else p("non évalué", PETIT),
                       p("" if r["points"] is None else f"{r['points']} / {r['points_max']}"),
                       p(r["observations"], PETIT), p(r["action_corrective"], PETIT), p(r["responsable"], PETIT),
                       p(r["delai"], PETIT)])
    elements += [p("Détail des critères", SECTION),
                 tableau(lignes, [largeur * x for x in (.04, .13, .31, .07, .06, .13, .13, .07, .06)])]

    if a["commentaire"]:
        elements += [p("Commentaire général", SECTION), p(a["commentaire"])]

    # Signatures
    sig = Table([[p("Signature de l'auditeur :", GRAS), p("Signature de la personne auditée :", GRAS)], ["", ""]],
                colWidths=[largeur / 2] * 2, rowHeights=[None, 18 * mm])
    sig.setStyle(TableStyle([("BOX", (0, 0), (0, -1), 0.4, GRIS_LIGNE), ("BOX", (1, 0), (1, -1), 0.4, GRIS_LIGNE),
                             ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    elements += [Spacer(1, 10), sig]

    def pied(canvas, doc_):
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(colors.HexColor("#64748B"))
        canvas.drawString(doc_.leftMargin, 6 * mm, f"Retail Expert · {rub['titre']} · fiche n°{a['id']}")
        canvas.drawRightString(doc_.leftMargin + doc_.width, 6 * mm, f"Page {doc_.page}")
        canvas.restoreState()

    doc.build(elements, onFirstPage=pied, onLaterPages=pied)
    return tampon.getvalue()
