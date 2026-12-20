---
name: "resolucao-dos-erros"
description: "Gera um PDF didático por teste com a resolução das questões que o usuário errou, deixou em branco ou chutou (cálculo destrinchado), guarda no Google Drive e envia no chat. Use quando a revisao-do-dia pedir ou o usuário pedir a resolução comentada de um teste."
---

# Resolução dos erros

Transforma o resultado de um teste em material de estudo: **um PDF por teste**, só com as questões que ele **errou**, **deixou em branco** ou **marcou como chutadas** (mesmo as acertadas no chute). Cada PDF é guardado no **Google Drive** e enviado no chat.

Reaproveita o que já existe:

| Peça | Para quê |
|---|---|
| relatório `.json` da `questoes-favoritas-tec` | o que ele marcou, o gabarito, o que chutou e o que riscou |
| `prova.json` ou o HTML do teste | enunciado, alternativas e comentários (o relatório não traz o texto) |
| método da `destrinchar-matematica` | estrutura das questões de cálculo (adaptada abaixo para PDF) |
| `pdf-didatico`: `assets/template.html`, `assets/katex/`, `scripts/gerar_pdf.py` | layout, fórmulas e geração do PDF |

## Pastas no Google Drive

```
Meu Drive/{drive.raiz}/
├── testes/<Matéria>/      relatórios .json   (questoes-favoritas-tec)
├── provas/<Matéria>/      provas .prova.json (questoes-favoritas-tec)
└── resolucoes/<Matéria>/  PDFs desta skill
    └── 2026-12-07 - Matemática - Porcentagem - Cesgranrio - Resolução.pdf
```

`{drive.raiz}` e `{fuso}` vêm da configuração (Passo 0). Conector do Google Drive (`mcp__Google_Drive__*`, carregue com ToolSearch). Pastas: `search_files` com `title = '<nome>' and mimeType = 'application/vnd.google-apps.folder' and parentId = '<id_pai>'` (`'root'` para o Meu Drive); a que faltar, crie com `create_file` (`contentMimeType: "application/vnd.google-apps.folder"`). Antes de criar uma pasta de matéria, procure uma equivalente sem acento e sem maiúsculas para não duplicar.

## Entrada

- **Chamada pela `revisao-do-dia`**: recebe os relatórios que o usuário escolheu (já estão no diretório de trabalho, e a prova costuma estar também). Não pergunte de novo se ele quer.
- **Chamada direta**: relatórios anexados (`/mnt/user-data/uploads/`), ou um teste que ele descreve ("o de Porcentagem de ontem"): ache o relatório em `{drive.raiz}/testes/<Matéria>/` e baixe com `download_file_content` (vem em base64).
- **Sem relatório** (fez no papel, ou só diz "errei a 3 e a 7; chutei a 5"): monte o `alvo.json` à mão com o que ele disser, no mesmo formato da saída do script.

## Passo 0 — Preparar

0. **Configuração.** Se a `revisao-do-dia` ou a `questoes-favoritas-tec` já passou a configuração, use essa. Senão, carregue o `estudos-config.json` como manda `references/configuracao.md` (seção 1). Chamada sozinha, esta skill não faz a configuração inicial: sem o arquivo, use os padrões de lá. Neste arquivo, `{campo}` é um valor da configuração.
1. Copie **exatamente** o bloco da seção "Script" no fim deste arquivo para `scripts_res/preparar_resolucao.py` (com a ferramenta Write).
2. Ache a pasta da skill `pdf-didatico` (`PD_DIR`, onde está o SKILL.md dela, por exemplo com `find / -path "*pdf-didatico/SKILL.md" 2>/dev/null`). Use o template, o KaTeX e o script dela; não precisa carregar a skill inteira.
3. Leia a skill `destrinchar-matematica` para pegar o **método**. Neste PDF, as regras de formato dela **não valem**: aqui a saída é arquivo, não chat, e as fórmulas vão em KaTeX, não em texto puro.
4. Com mais de um teste, crie uma lista de tarefas (TaskCreate) com uma linha por teste.

## Passo 1 — Ligar o relatório à prova

A prova pode estar em três lugares. Procure nesta ordem e pare quando achar:

1. **Diretório de trabalho**: `prova.json`, `prova_*.json` e os `*.html` gerados nesta conversa.
2. **Drive**: `{drive.raiz}/provas/<Matéria>/`, arquivos com o assunto e a banca do relatório no nome (`title contains`). Baixe os candidatos.
3. **O próprio HTML do teste**: peça uma vez: "Não achei as questões desse teste. Anexa o HTML dele (o arquivo que você abriu para fazer a prova)?". O HTML traz a prova inteira dentro.

```bash
TZ={fuso} python3 scripts_res/preparar_resolucao.py relatorio.json <candidatos...> -o alvo.json
```

O `TZ` faz a data do teste sair no fuso do usuário. O script calcula o `id_prova` de cada candidato do mesmo jeito que o HTML calcula, confere os gabaritos e grava o `alvo.json`. Esse arquivo tem o cabeçalho do teste, o `nome_pdf` e, para cada questão a resolver, a questão completa da prova com `motivo` (`erro`, `chute-erro`, `branco` ou `chute-acerto`), `marcada`, `riscadas` e `riscou_a_correta`.

- Código 3 (nenhuma prova casa): vá para o próximo lugar da lista acima.
- `ligacao: "materia+assunto+gabaritos"`: a prova foi achada pelo conteúdo, não pelo id. Siga, e mencione isso no resumo.
- **Nada a resolver** (gabaritou sem chutes): não gere PDF; diga isso em uma linha.

## Passo 2 — Resolver antes de explicar

Para cada questão do `alvo.json`, resolva **do zero** antes de escrever, como manda o Passo 1 da `destrinchar-matematica`. As provas foram geradas por IA e o gabarito pode estar errado. Se a sua resposta divergir, refaça com cuidado. Se o gabarito estiver mesmo errado:

- no PDF, diga isso na abertura da questão e explique a resposta certa;
- no resumo do chat, avise qual questão foi.

Em lei, norma ou jurisprudência, confirme o texto vigente com WebSearch antes de explicar.

## Passo 3 — Escrever o HTML

Use `PD_DIR/assets/template.html` como base: o CSS, as caixas e o KaTeX já estão lá. Escreva as fórmulas em KaTeX: `\( ... \)` no meio da linha e `$$ ... $$` em destaque. **Nunca** escreva fórmula como texto puro. Deixe cada passo de conta em uma linha (ou `.passo`) própria.

**Capa compacta** (`.capa`): no template ela ocupa uma página inteira. Aqui, acrescente no `<style>` a regra `.capa{height:auto;padding:8mm 0 4mm;page-break-after:auto;break-after:auto}`, para a capa e o mapa caberem na primeira página. Conteúdo: "Resolução comentada", `Matéria: Assunto`, banca, data do teste e o resumo (acertos, erros, em branco, chutes; nota líquida se for CEBRASPE). Na linha de baixo: "Neste material: N questões (X erradas, Y em branco, Z chutadas)".

**Mapa** (`.mapa`): uma linha por questão, com número, motivo (❌ errou · ⬜ em branco · 🎲 chutou · 🎲✅ acertou no chute) e ponto treinado. Depois, **um parágrafo** sobre o padrão dos erros, se houver um (ex.: "três dos quatro erros vêm de tratar aumentos sucessivos como soma de porcentagens").

**Uma seção por questão**, nesta ordem:

1. Cabeçalho: `Questão N`, o motivo e a origem (`origem_tec`), se houver.
2. Enunciado completo, com `texto_base` se houver, e as alternativas (`.alternativas`). Na alternativa correta, ✅. Na que ele marcou, se for errada, ❌ "sua resposta". Se ele riscou a correta, marque-a também como "você riscou esta". Em certo/errado, mostre o julgamento dele e o gabarito.
3. A explicação, conforme o tipo de questão:

**Questão de cálculo** (matemática, raciocínio lógico, matemática financeira, estatística, física, química): siga a estrutura da `destrinchar-matematica`.
- **O que a questão está pedindo**: o enunciado em linguagem direta e o tipo de problema ("é regra de três composta disfarçada").
- **Passo a passo destrinchado** (`.box-resolvido` com `.passo`): em cada passagem, *o que foi feito*, *por que* e *de onde saiu* (propriedade ou fórmula, com nome). Mostre os passos intermediários e a origem de todo número que aparecer.
- **O pulo do gato** (`.box-dica`): a sacada que faz a questão sair.
- **Caminhos alternativos**: pelo menos um, quando existir. Prefira o mais rápido para prova (testar alternativas, atribuir valores, ordem de grandeza), depois o conceitual e depois o visual. Diga quando usar cada um.
- **Onde isso costuma dar errado** (`.box-atencao`): comece pela alternativa que **ele** marcou e refaça a conta errada que leva até ela. Diga se o erro parece de conceito, de conta ou de leitura do enunciado.

**Questão de teoria** (português, legislação, conhecimentos específicos): explicação didática no estilo da `pdf-didatico`.
- **O que a questão cobra**: o conceito, o artigo ou a regra.
- **A explicação**: do concreto para o abstrato. Use `.box-definicao` para o conceito e `.box-exemplo` para um exemplo curto.
- **Por que a correta está certa e cada errada está errada**: use o `comentario` e os `comentarios_alternativas` como base, reescritos para ensinar, sem copiar.
- **A armadilha em que ele caiu** (`.box-atencao`): por que a alternativa marcada é tentadora e como reconhecê-la na próxima.
- **Dica** (`.box-dica`): mnemônico ou atalho, só se ajudar de verdade.

**Ajustes por motivo:**
- `branco`: comece mostrando **como começar** a questão, porque foi aí que ele travou.
- `chute-acerto`: pode ser mais enxuta, mas sem cortar o porquê. Abra com "Você acertou no chute: aqui está o raciocínio para acertar com certeza da próxima vez."
- `riscou_a_correta`: sinal de confusão entre dois conceitos. Coloque os dois lado a lado.

**Fechamento**: uma seção "Para levar para a prova", com 3 a 6 tópicos tirados dos pulos do gato e das armadilhas deste teste. Sem exercícios novos (para treinar, a `questoes-favoritas-tec` já gera questões parecidas).

Escrita: português do Brasil, tom de professor explicando no quadro. Sem "é fácil ver que" nem "claramente". Conciso, mas **nunca corte o porquê**.

## Passo 4 — Gerar e conferir o PDF

```bash
python3 PD_DIR/scripts/gerar_pdf.py resolucao.html "<nome_pdf do alvo.json>" --titulo "<Matéria>: <Assunto> — Resolução"
```

Converta 2 ou 3 páginas em imagem (`pdftoppm -png -r 70 -f 1 -l 3`) e abra-as com Read. Confira se as fórmulas renderizaram, se nenhuma caixa ficou cortada na quebra de página e se as marcas ✅/❌ estão nas alternativas certas. Corrija e gere de novo se precisar.

## Passo 5 — Guardar no Drive e entregar

Para cada PDF, assim que ficar pronto (sem esperar os outros):

1. Garanta a pasta `{drive.raiz}/resolucoes/<Matéria>/`.
2. Se já existir um arquivo com o mesmo nome, não sobrescreva: acrescente ` - 2`, ` - 3`.
3. Suba com `create_file`:
   - `title`: o `nome_pdf`;
   - `parentId`: o id da pasta;
   - `contentMimeType: "application/pdf"` e `disableConversionToGoogleType: true`;
   - `base64Content`: uma referência ao arquivo, `sha256:<hash>:<caminho absoluto>` (o hash vem de `sha256sum`). Não cole o base64.
4. Envie o PDF no chat com `SendUserFile` (`display: "render"`).

Guardar no Drive o PDF que ele pediu faz parte do pedido: faça sem pedir confirmação. Se o Drive não estiver disponível, entregue só no chat e avise em uma linha que o PDF ficou sem cópia.

Resumo final, curto, com uma linha por teste: nome do PDF, quantas questões entraram (erradas, em branco, chutadas), pasta do Drive (com o link `https://drive.google.com/file/d/<id>/view`) e o padrão de erro, se houver. Avise também se algum gabarito da prova estava errado.

## Princípios

- **Um PDF por teste**, mesmo que sejam vários testes da mesma matéria.
- **O que vale é o porquê.** Só dizer a letra certa não ensina nada.
- **Leia, não altere.** Relatórios e provas no Drive são só lidos; esta skill só cria PDFs em `resolucoes/`.
- **Se uma peça falhar, as outras seguem.** Prova não encontrada para um teste: peça o HTML desse teste e siga com os outros.

---

## Script

Copie o bloco **exatamente** para `scripts_res/preparar_resolucao.py` (Passo 0).

```python
#!/usr/bin/env python3
"""Liga um relatório de desempenho (.json da questoes-favoritas-tec) à prova que o gerou
e separa as questões que vão para o PDF de resolução: erradas, em branco e chutadas.

A prova pode vir como prova.json ou como o próprio HTML do teste (ele traz a prova embutida).
A ligação é feita pelo id_prova, calculado exatamente como o HTML calcula.

Uso:
    python3 preparar_resolucao.py relatorio.json candidato1 [candidato2 ...] -o alvo.json
    python3 preparar_resolucao.py --id prova.json|teste.html      (só mostra o id_prova)

Saída (alvo.json): cabeçalho do teste (matéria, assunto, banca, data local, resumo,
nome-base dos arquivos) e a lista "questoes" com a questão completa da prova
mais os campos do relatório e o "motivo" (erro, branco, chute-acerto, chute-erro).
Código de saída 3 quando nenhum candidato casa com o relatório.
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path


def js_hash(s: str) -> str:
    """Mesmo hash djb2 do HTML (sobre unidades UTF-16, com overflow de 32 bits), em base 36."""
    h = 5381
    data = s.encode("utf-16-le")
    for i in range(0, len(data), 2):
        c = data[i] | (data[i + 1] << 8)
        h = ((h << 5) + h + c) & 0xFFFFFFFF
    if h == 0:
        return "0"
    dig = "0123456789abcdefghijklmnopqrstuvwxyz"
    out = ""
    while h:
        h, r = divmod(h, 36)
        out = dig[r] + out
    return out


def js_str(v) -> str:
    if v is None:
        return "undefined"
    if isinstance(v, bool):
        return "true" if v else "false"
    return str(v)


def id_prova(prova: dict) -> str:
    qs = prova.get("questoes") or []
    primeiro = (qs[0].get("enunciado") if qs else "") or ""
    return js_hash(js_str(prova.get("titulo")) + "|" + str(len(qs)) + "|" + primeiro)


def carregar_prova(path: Path) -> dict:
    txt = path.read_text(encoding="utf-8")
    if path.suffix.lower() in (".html", ".htm"):
        m = re.search(r"const\s+PROVA\s*=\s*", txt)
        if not m:
            raise ValueError("HTML sem 'const PROVA ='")
        prova, _ = json.JSONDecoder().raw_decode(txt, m.end())
        if not isinstance(prova, dict):
            raise ValueError("PROVA vazia no HTML")
        return prova
    return json.loads(txt)


def numerar(prova: dict) -> dict:
    out = {}
    for i, q in enumerate(prova.get("questoes") or []):
        n = q.get("numero") if q.get("numero") is not None else i + 1
        out[str(n)] = q
    return out


def gabaritos_batem(prova: dict, rel: dict) -> bool:
    pq = numerar(prova)
    rq = rel.get("questoes") or []
    if len(pq) != len(rq):
        return False
    for r in rq:
        q = pq.get(str(r.get("numero")))
        if q is None or str(q.get("gabarito", "")).strip().upper() != str(r.get("gabarito", "")).strip().upper():
            return False
    return True


def fuso():
    """Fuso do usuário, vindo da variável TZ (a skill passa o da configuração)."""
    tz = os.environ.get("TZ")
    if tz:
        try:
            from zoneinfo import ZoneInfo
            return ZoneInfo(tz)
        except Exception:
            pass
    return timezone(timedelta(hours=-3))


def data_local(iso: str) -> str:
    try:
        d = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except Exception:
        return datetime.now(fuso()).strftime("%Y-%m-%d")
    return d.astimezone(fuso()).strftime("%Y-%m-%d")


def limpa(s) -> str:
    s = re.sub(r"[^\w .\-]+", " ", str(s or ""), flags=re.UNICODE)
    return re.sub(r"\s+", " ", s).strip()[:40]


def motivo(r: dict):
    st, ch = r.get("status"), bool(r.get("chutou"))
    if st == "erro":
        return "chute-erro" if ch else "erro"
    if st == "branco":
        return "branco"
    if st == "acerto" and ch:
        return "chute-acerto"
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("relatorio", nargs="?")
    ap.add_argument("candidatos", nargs="*")
    ap.add_argument("-o", "--saida", default="alvo.json")
    ap.add_argument("--id", dest="so_id")
    a = ap.parse_args()

    if a.so_id:
        print(id_prova(carregar_prova(Path(a.so_id))))
        return
    if not a.relatorio or not a.candidatos:
        ap.error("informe o relatório e pelo menos um candidato (prova.json ou HTML)")

    rel = json.loads(Path(a.relatorio).read_text(encoding="utf-8"))
    if rel.get("tipo_arquivo") != "relatorio-desempenho-tec":
        sys.exit("Não é um relatório da questoes-favoritas-tec (tipo_arquivo diferente).")

    forte, fraco = None, None
    for c in a.candidatos:
        p = Path(c)
        try:
            prova = carregar_prova(p)
        except Exception as e:
            print(f"ignorado {p.name}: {e}", file=sys.stderr)
            continue
        if id_prova(prova) == rel.get("id_prova") and gabaritos_batem(prova, rel):
            forte = (p, prova)
            break
        if fraco is None and gabaritos_batem(prova, rel) \
                and limpa(prova.get("materia")) == limpa(rel.get("materia")) \
                and limpa(prova.get("assunto_revisao")) == limpa(rel.get("assunto_revisao")):
            fraco = (p, prova)

    achado = forte or fraco
    if not achado:
        print("NENHUMA prova casa com este relatório.", file=sys.stderr)
        sys.exit(3)
    p, prova = achado
    pq = numerar(prova)

    alvo = []
    for r in rel.get("questoes") or []:
        m = motivo(r)
        if not m:
            continue
        q = dict(pq.get(str(r.get("numero")), {}))
        q.update({
            "motivo": m,
            "status": r.get("status"),
            "marcada": r.get("marcada"),
            "gabarito_relatorio": r.get("gabarito"),
            "riscadas": r.get("riscadas") or [],
            "riscou_a_correta": bool(r.get("riscou_a_correta")),
            "chutou": bool(r.get("chutou")),
        })
        alvo.append(q)

    dia = data_local(rel.get("data", ""))
    assunto = rel.get("assunto_revisao") or prova.get("assunto_revisao") or rel.get("prova") or "Teste"
    partes = [dia, limpa(rel.get("materia") or prova.get("materia")), limpa(assunto), limpa(rel.get("banca") or prova.get("banca"))]
    base = " - ".join(x for x in partes if x)

    cont = {k: sum(1 for q in alvo if q["motivo"] == k) for k in ("erro", "chute-erro", "branco", "chute-acerto")}
    out = {
        "prova_arquivo": p.name,
        "ligacao": "id_prova" if forte else "materia+assunto+gabaritos",
        "id_prova": rel.get("id_prova"),
        "titulo": prova.get("titulo"),
        "materia": rel.get("materia") or prova.get("materia"),
        "assunto": assunto,
        "banca": rel.get("banca") or prova.get("banca"),
        "tipo": rel.get("tipo") or prova.get("tipo"),
        "pontuacao": prova.get("pontuacao"),
        "data_teste": dia,
        "resumo": rel.get("resumo"),
        "total": rel.get("total"),
        "nome_base": base,
        "nome_pdf": base + " - Resolução.pdf",
        "contagem": cont,
        "questoes": alvo,
    }
    Path(a.saida).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Prova: {p.name} (ligação por {out['ligacao']})")
    print(f"Para resolver: {len(alvo)} de {rel.get('total')} — erros {cont['erro'] + cont['chute-erro']} "
          f"(no chute {cont['chute-erro']}), em branco {cont['branco']}, acertos no chute {cont['chute-acerto']}")
    print(f"PDF: {out['nome_pdf']}")


if __name__ == "__main__":
    main()
```