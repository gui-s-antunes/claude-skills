#!/usr/bin/env python3
"""Gera o PDF da prova: caderno de questões, folha de gabarito e resolução comentada.

Uso: python3 gerar_pdf.py prova.json saida.pdf
Requer: reportlab  (pip install reportlab)
"""
import json
import re
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (KeepTogether, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

# ---------- fontes com acentuação ----------
CANDIDATAS = [
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf"),
    ("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
     "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf"),
    ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/ariali.ttf", "C:/Windows/Fonts/arialbi.ttf"),
    ("/Library/Fonts/Arial.ttf", "/Library/Fonts/Arial Bold.ttf", "/Library/Fonts/Arial Italic.ttf", "/Library/Fonts/Arial Bold Italic.ttf"),
]
FONTE, FONTE_B = "Helvetica", "Helvetica-Bold"
for r, b, i, bi in CANDIDATAS:
    if all(Path(p).exists() for p in (r, b, i, bi)):
        pdfmetrics.registerFont(TTFont("Q", r)); pdfmetrics.registerFont(TTFont("Q-B", b))
        pdfmetrics.registerFont(TTFont("Q-I", i)); pdfmetrics.registerFont(TTFont("Q-BI", bi))
        pdfmetrics.registerFontFamily("Q", normal="Q", bold="Q-B", italic="Q-I", boldItalic="Q-BI")
        FONTE, FONTE_B = "Q", "Q-B"
        break

AZUL = colors.HexColor("#1f5fbf")
CINZA = colors.HexColor("#636b7d")
LINHA = colors.HexColor("#d9dde5")
FUNDO = colors.HexColor("#f3f5f9")
VERDE = colors.HexColor("#17803d")

st = {
    "titulo": ParagraphStyle("titulo", fontName=FONTE_B, fontSize=17, leading=21, spaceAfter=4),
    "sub": ParagraphStyle("sub", fontName=FONTE, fontSize=10, leading=14, textColor=CINZA),
    "h2": ParagraphStyle("h2", fontName=FONTE_B, fontSize=14, leading=18, spaceBefore=4, spaceAfter=10, textColor=AZUL),
    "qhead": ParagraphStyle("qhead", fontName=FONTE_B, fontSize=10.5, leading=14, spaceBefore=6, spaceAfter=3),
    "corpo": ParagraphStyle("corpo", fontName=FONTE, fontSize=10.5, leading=15, spaceAfter=5),
    "base": ParagraphStyle("base", fontName=FONTE, fontSize=9.8, leading=14),
    "alt": ParagraphStyle("alt", fontName=FONTE, fontSize=10.5, leading=14.5, leftIndent=22, firstLineIndent=-22, spaceAfter=3),
    "inst": ParagraphStyle("inst", fontName=FONTE, fontSize=9.5, leading=13.5),
    "gab": ParagraphStyle("gab", fontName=FONTE, fontSize=10, leading=13, alignment=TA_CENTER),
    "com": ParagraphStyle("com", fontName=FONTE, fontSize=10, leading=14.5, spaceAfter=4),
    "comalt": ParagraphStyle("comalt", fontName=FONTE, fontSize=9.5, leading=13.5, leftIndent=22, firstLineIndent=-22, spaceAfter=2, textColor=colors.HexColor("#333a48")),
}


def md(texto):
    """Converte a formatação leve do JSON (**negrito**, *itálico*, \\n) para o markup do reportlab."""
    s = str(texto or "")
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s, flags=re.S)
    s = re.sub(r"(?<![*\w])\*([^*\n]+?)\*(?!\*)", r"<i>\1</i>", s)
    return s.replace("\n", "<br/>")


def paragrafos(texto, estilo):
    blocos = [b for b in re.split(r"\n{2,}", str(texto or "").strip()) if b.strip()]
    return [Paragraph(md(b), estilo) for b in blocos]


def caixa(flowables, fundo=FUNDO, borda=LINHA):
    t = Table([[flowables]], colWidths=["100%"])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), fundo), ("BOX", (0, 0), (-1, -1), 0.6, borda),
        ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return t


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    prova = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    ce = prova.get("tipo") == "certo_errado"
    pt = {"acerto": 1, "erro": 0, "branco": 0, **(prova.get("pontuacao") or {})}
    qs = prova["questoes"]
    rotulo = "Item" if ce else "Questão"
    titulo = prova.get("titulo") or "Simulado"

    def rodape(canvas, doc):
        canvas.saveState()
        canvas.setFont(FONTE, 8)
        canvas.setFillColor(CINZA)
        canvas.drawString(18 * mm, 10 * mm, f"{titulo} — {prova.get('banca', '')}"[:110])
        canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Página {doc.page}")
        canvas.setStrokeColor(LINHA)
        canvas.line(18 * mm, 14 * mm, A4[0] - 18 * mm, 14 * mm)
        canvas.restoreState()

    doc = SimpleDocTemplate(sys.argv[2], pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=16 * mm, bottomMargin=20 * mm, title=titulo,
                            author=f"Simulado {prova.get('banca', '')}")
    E = []

    # ---------- capa / cabeçalho ----------
    E.append(Paragraph(md(titulo), st["titulo"]))
    sub = " · ".join(x for x in [prova.get("banca"), prova.get("orgao"), prova.get("cargo")] if x)
    E.append(Paragraph(md(f"{sub} · {len(qs)} {'itens' if ce else 'questões'}"), st["sub"]))
    if prova.get("fonte"):
        E.append(Paragraph(md(f"Material de origem: {prova['fonte']}"), st["sub"]))
    E.append(Spacer(1, 8))
    inst = []
    if ce:
        inst.append("Julgue cada item como <b>CERTO (C)</b> ou <b>ERRADO (E)</b>.")
    else:
        n_alt = len(qs[0].get("alternativas") or [])
        inst.append(f"Cada questão tem {n_alt} alternativas e apenas uma correta.")
    if pt["erro"] < 0:
        extra = " Cada item errado anula um item certo." if pt["erro"] == -pt["acerto"] else ""
        inst.append(f"Pontuação: acerto +{pt['acerto']:g}; erro {pt['erro']:g}; em branco {pt['branco']:g}.{extra} Deixar em branco não desconta pontos.")
    else:
        inst.append("Respostas erradas não descontam pontos.")
    inst.append("O gabarito e a resolução comentada estão ao final do caderno.")
    if prova.get("instrucoes"):
        inst.append(md(prova["instrucoes"]))
    E.append(caixa([Paragraph("<b>Instruções</b>", st["inst"])] + [Paragraph("• " + i, st["inst"]) for i in inst]))
    E.append(Spacer(1, 10))

    # ---------- questões ----------
    base_anterior = None
    for q in qs:
        bloco = []
        meta = f"{rotulo} {q['numero']}"
        if q.get("assunto"):
            meta += f'  <font color="#636b7d" size="9">· {md(q["assunto"])}</font>'
        base = (q.get("texto_base") or "").strip()
        if base and base != base_anterior:
            E.append(Spacer(1, 4))
            E.append(caixa(paragrafos(base, st["base"])))
            E.append(Spacer(1, 2))
        base_anterior = base or base_anterior
        bloco.append(Paragraph(meta, st["qhead"]))
        bloco += paragrafos(q["enunciado"], st["corpo"])
        if ce:
            bloco.append(Paragraph("(&nbsp;&nbsp;&nbsp;) Certo&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;(&nbsp;&nbsp;&nbsp;) Errado", st["alt"]))
        else:
            for a in q.get("alternativas") or []:
                bloco.append(Paragraph(f"<b>({a['letra']})</b>&nbsp;&nbsp;{md(a['texto'])}", st["alt"]))
        bloco.append(Spacer(1, 8))
        E.append(KeepTogether(bloco))

    # ---------- gabarito ----------
    E.append(PageBreak())
    E.append(Paragraph("Gabarito", st["h2"]))
    cols = 10
    celulas = [(str(q["numero"]), str(q["gabarito"]).upper()) for q in qs]
    linhas = []
    for i in range(0, len(celulas), cols):
        fatia = celulas[i:i + cols] + [("", "")] * (cols - len(celulas[i:i + cols]))
        linhas.append([Paragraph(f'<font color="#636b7d">{n}</font>', st["gab"]) for n, _ in fatia])
        linhas.append([Paragraph(f"<b>{g}</b>", st["gab"]) for _, g in fatia])
    tab = Table(linhas, colWidths=[(A4[0] - 36 * mm) / cols] * cols)
    estilo = [("GRID", (0, 0), (-1, -1), 0.5, LINHA), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
              ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
    for r in range(0, len(linhas), 2):
        estilo.append(("BACKGROUND", (0, r), (-1, r), FUNDO))
    tab.setStyle(TableStyle(estilo))
    E.append(tab)
    if ce:
        E.append(Spacer(1, 6))
        E.append(Paragraph("C = Certo · E = Errado", st["sub"]))

    # ---------- resolução comentada ----------
    E.append(Spacer(1, 22))
    E.append(Paragraph("Resolução comentada", st["h2"]))
    for q in qs:
        g = str(q["gabarito"]).upper()
        gtxt = ("CERTO" if g == "C" else "ERRADO") if ce else g
        cab = f'{rotulo} {q["numero"]} — Gabarito: <font color="#17803d">{gtxt}</font>'
        if q.get("assunto"):
            cab += f'  <font color="#636b7d" size="9">· {md(q["assunto"])}</font>'
        bloco = [Paragraph(cab, st["qhead"])]
        bloco += paragrafos(q.get("comentario"), st["com"])
        ca = q.get("comentarios_alternativas") or {}
        if ca and not ce:
            for a in q.get("alternativas") or []:
                txt = ca.get(a["letra"]) or ca.get(a["letra"].lower())
                if txt:
                    cor = "#17803d" if a["letra"].upper() == g else "#333a48"
                    bloco.append(Paragraph(f'<font color="{cor}"><b>({a["letra"]})</b></font>&nbsp;&nbsp;{md(txt)}', st["comalt"]))
        bloco.append(Spacer(1, 6))
        E.append(KeepTogether(bloco[:3]))
        E += bloco[3:]

    doc.build(E, onFirstPage=rodape, onLaterPages=rodape)
    print(f"PDF gerado: {sys.argv[2]} ({len(qs)} {'itens' if ce else 'questões'}, fonte {FONTE})")


if __name__ == "__main__":
    main()
