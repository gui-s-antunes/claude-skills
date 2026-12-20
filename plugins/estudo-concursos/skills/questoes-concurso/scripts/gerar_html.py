#!/usr/bin/env python3
"""Gera a página HTML interativa a partir do prova.json.

Uso: python3 gerar_html.py prova.json saida.html
"""
import html
import json
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "prova_template.html"
MARCA = "/*__PROVA_JSON__*/null"


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    prova = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    tpl = TEMPLATE.read_text(encoding="utf-8")
    if MARCA not in tpl:
        sys.exit("Template sem o marcador de dados.")
    # JSON seguro dentro de <script>: evita fechar a tag e problemas com U+2028/2029
    dados = (json.dumps(prova, ensure_ascii=False)
             .replace("</", "<\\/")
             .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))
    out = tpl.replace(MARCA, dados, 1)
    titulo = html.escape(prova.get("titulo") or "Simulado")
    out = out.replace("<title>Simulado</title>", f"<title>{titulo}</title>", 1)
    Path(sys.argv[2]).write_text(out, encoding="utf-8")
    print(f"HTML gerado: {sys.argv[2]} ({len(prova.get('questoes', []))} questões)")


if __name__ == "__main__":
    main()
