#!/usr/bin/env python3
"""Gera um PDF a partir de um HTML (template da skill pdf-didatico).

Usa o Chromium já instalado no ambiente (via Playwright) para imprimir o HTML
em PDF com fundo colorido, fórmulas KaTeX renderizadas e numeração de página.

Uso:
    python gerar_pdf.py conteudo.html saida.pdf [--titulo "Texto do rodapé"]
"""
import argparse
import pathlib
import sys


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("html", help="arquivo HTML de entrada")
    ap.add_argument("pdf", help="arquivo PDF de saída")
    ap.add_argument("--titulo", default="", help="texto opcional do rodapé (além do nº de página)")
    args = ap.parse_args()

    html_path = pathlib.Path(args.html).resolve()
    pdf_path = pathlib.Path(args.pdf).resolve()
    if not html_path.exists():
        sys.exit(f"HTML não encontrado: {html_path}")

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Playwright não instalado. Rode: pip install playwright --break-system-packages")

    # Usa a cópia local do KaTeX (bundled na skill) no lugar do CDN — funciona offline
    # e em sandboxes que bloqueiam o cdnjs. Se os assets não existirem, mantém o CDN.
    katex_dir = pathlib.Path(__file__).resolve().parent.parent / "assets" / "katex"
    html_text = html_path.read_text(encoding="utf-8")
    if katex_dir.exists():
        subs = {
            "https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.css": (katex_dir / "katex.min.css").as_uri(),
            "https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.js": (katex_dir / "katex.min.js").as_uri(),
            "https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/contrib/auto-render.min.js": (katex_dir / "auto-render.min.js").as_uri(),
        }
        for cdn, local in subs.items():
            html_text = html_text.replace(cdn, local)
    render_path = html_path.with_name(html_path.stem + ".render.html")
    render_path.write_text(html_text, encoding="utf-8")

    footer = (
        '<div style="width:100%;font-size:8.5pt;color:#6b7280;'
        'display:flex;justify-content:space-between;padding:0 12mm;">'
        f"<span>{args.titulo}</span>"
        '<span>Página <span class="pageNumber"></span> de <span class="totalPages"></span></span>'
        "</div>"
    )

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(render_path.as_uri(), wait_until="networkidle")
        # Espera o KaTeX terminar (o template seta window.__katexDone).
        try:
            page.wait_for_function("window.__katexDone === true", timeout=15000)
        except Exception:
            print("Aviso: KaTeX não sinalizou renderização (sem internet ou sem fórmulas). Seguindo.")
        page.pdf(
            path=str(pdf_path),
            format="A4",
            print_background=True,
            margin={"top": "16mm", "bottom": "18mm", "left": "14mm", "right": "14mm"},
            display_header_footer=True,
            header_template="<div></div>",
            footer_template=footer,
        )
        browser.close()

    render_path.unlink(missing_ok=True)
    print(f"PDF gerado: {pdf_path}")


if __name__ == "__main__":
    main()
