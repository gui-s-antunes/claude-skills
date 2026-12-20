---
name: revisao-espacada
description: "Sistema simples de revisão espaçada em CSV, com ciclo infinito de revisões (1, 3, 7, 14, 30 dias e depois dobrando) e cópia de segurança no Google Drive. Use sempre que o usuário registrar um assunto novo para revisar (\"registra aí: derivadas\", \"estudei X hoje\"), perguntar o que precisa revisar (\"o que tem para estudar hoje?\", \"o que está pendente?\"), avisar que revisou algo (\"revisei X\", \"terminei a revisão de Y\"), ou pedir status/histórico das revisões, adiar, pular ou remover um assunto."
---

# Revisão Espaçada

Sistema leve de repetição espaçada baseado num único arquivo CSV. O ciclo é infinito: um assunto nunca "termina" sozinho, os intervalos apenas continuam crescendo. A única forma de parar de revisar algo é remover o assunto.

## Configuração

Tudo o que é do usuário vem do `estudos-config.json`. Se outra skill já passou a configuração, use essa; senão, carregue como manda `references/configuracao.md` (seção 1). Chamada sozinha, esta skill **não** faz a configuração inicial: sem o arquivo, use os padrões de lá e, depois da primeira resposta da conversa, diga uma vez, em uma linha, que "configurar meus estudos" ajusta pasta, fuso e intervalos. Se o usuário pedir para configurar ou mudar a configuração, siga as seções 4 e 5 de `configuracao.md`.

Campos usados aqui (`{campo}` neste arquivo é um valor da configuração):
- `{fuso}` — o "hoje" das revisões;
- `{drive.raiz}` — pasta raiz dos estudos no Meu Drive (padrão `Claude Estudos`);
- `{revisao_espacada.csv_local}` — caminho do CSV no computador, ou `null`;
- `{revisao_espacada.intervalos}` — dias das primeiras revisões (padrão `[1, 3, 7, 14, 30]`).

## Arquivo de dados (Google Drive + cópia local opcional)

| Onde | Caminho | Papel |
|---|---|---|
| **Local** (só se `csv_local` estiver configurado) | `{revisao_espacada.csv_local}` | Principal quando existe. Sempre tente primeiro. |
| **Google Drive** | `{drive.raiz}/revisao-espacada/revisoes.csv` | Principal quando não há local; senão, cópia de segurança usada quando o local falhar. |

`{drive.raiz}` é a pasta raiz no "Meu Drive" que as skills de estudo compartilham (a `questoes-favoritas-tec` guarda os testes em `{drive.raiz}/testes/`).

Se o CSV não existir em nenhum dos lugares configurados, crie-o com o cabeçalho abaixo.

### Colunas

```
id,assunto,materia,data_registro,estagio,ultima_revisao,proxima_revisao,status,notas
```

- `id` — inteiro sequencial, nunca reutilizado
- `assunto` — texto livre, como o usuário falou
- `materia` — agrupador opcional (ex.: Cálculo, Direito Constitucional). Vazio se não informado
- `data_registro` — `YYYY-MM-DD` do primeiro registro
- `estagio` — inteiro a partir de 0, sem limite superior. Indica quantas revisões já foram feitas
- `ultima_revisao` — `YYYY-MM-DD` da última revisão concluída, vazio no estágio 0
- `proxima_revisao` — `YYYY-MM-DD` da próxima revisão devida
- `status` — `ativo` (o ciclo é infinito, então fica assim para sempre a menos que o assunto seja removido)
- `notas` — texto livre opcional

Campos com vírgula devem ser escritos entre aspas duplas.

## Escala de intervalos

Com os intervalos padrão (`[1, 3, 7, 14, 30]`):

```
estágio 0 → 1 dia    (primeira revisão)
estágio 1 → 3 dias
estágio 2 → 7 dias
estágio 3 → 14 dias
estágio 4 → 30 dias
estágio 5 → 60 dias
estágio 6 → 120 dias
estágio 7 → 240 dias
...                   (a partir daqui, sempre dobra o intervalo anterior)
```

Com `{revisao_espacada.intervalos}` diferente, a lista configurada substitui as cinco primeiras linhas e, depois do último valor, o intervalo continua dobrando.

O ciclo nunca termina: não existe "estágio final" nem status `concluido` automático. Quanto mais o assunto é revisado, mais o intervalo dobra, mas a revisão continua sendo agendada indefinidamente.

**Regra de atraso:** a próxima data é sempre contada a partir da data real da revisão, não da data agendada. Se o usuário revisou 3 dias atrasado, o próximo intervalo começa a contar de hoje.

## Sempre use o script

Nunca edite o CSV manualmente nem calcule datas de cabeça. Use:

```
TZ={fuso} INTERVALOS={intervalos separados por vírgula} python3 <pasta-de-dados>/spaced.py <comando> [args]
```

Exemplo com os padrões: `TZ=America/Sao_Paulo INTERVALOS=1,3,7,14,30 python3 spaced.py due`.

O script lê e grava o `revisoes.csv` **da mesma pasta onde ele está**. Sempre (re)crie o `spaced.py` a partir da seção "Código do script" no fim deste arquivo, na pasta onde o CSV estiver, para garantir a versão atual.

Rode sempre com `TZ` e `INTERVALOS`. Sem `TZ`, a nuvem roda em UTC e, à noite no Brasil, já está no "dia seguinte": o `due` erra. Sem `INTERVALOS`, o script usa os padrões.

### Como acessar o CSV local

Só quando `{revisao_espacada.csv_local}` não é `null`. Pasta do CSV = a pasta desse caminho. Use o que a sessão tiver, nesta ordem:

1. **Ferramentas do Cowork** (`mcp__workspace__bash`), quando a sessão for de lá: se a pasta do CSV não estiver acessível, peça-a com `mcp__cowork__request_cowork_directory`.
2. **Ferramentas `mcp__remote-devices__`** (sessão na nuvem ligada ao computador): funciona mesmo sem shell no computador:
   - se a pasta não estiver conectada, peça com `device_request_folder_access` (a pasta do CSV);
   - `device_stage_files` no `revisoes.csv` (anote o `mtimeMs` devolvido) → copie para uma pasta de trabalho, ex. `~/rev/`, escreva o `spaced.py` lá e rode;
   - depois de um comando que **grava** (`add`, `done`, `snooze`, `remove`, `reset`, `set`), devolva o arquivo com `device_commit_files`, passando o `mtimeMs` como `expectedMtimeMs`. Comandos de leitura (`due`, `list`) não precisam devolver nada.
3. Nenhuma das duas disponível, ou o acesso falhou (computador desligado, app fechado, pasta negada) → **use a cópia do Drive** (abaixo) e avise em uma linha: "Seu computador não respondeu; usei a cópia do Google Drive. Sincronizo o arquivo local na próxima vez."

Com `csv_local: null`, o Drive é o único lugar: leia e grave só nele, sem avisos sobre o computador.

### Cópia no Google Drive

Use o conector do Google Drive (`mcp__Google_Drive__*`, carregue com ToolSearch). Se ele não existir na sessão, siga só com o local e avise uma vez que a cópia no Drive ficou desatualizada. Sem Drive **e** sem `csv_local`, não há onde guardar: sugira conectar o Drive (SearchMcpRegistry → SuggestConnectors) e, enquanto isso, trabalhe com um CSV temporário no diretório de trabalho, avisando que ele não fica salvo.

**Localizar as pastas** (guarde os IDs durante a conversa; se a configuração foi lida do Drive, o id da raiz já é conhecido):
- raiz: `search_files` com `title = '{drive.raiz}' and mimeType = 'application/vnd.google-apps.folder' and parentId = 'root'`;
- subpasta: `title = 'revisao-espacada' and mimeType = 'application/vnd.google-apps.folder' and parentId = '<id_raiz>'`;
- arquivo: `title = 'revisoes.csv' and parentId = '<id_subpasta>'` (pegue o `id` e o `modifiedTime`).
- Pasta que não existir: crie com `create_file` (`title`, `contentMimeType: "application/vnd.google-apps.folder"`, `parentId`).

**Ler a cópia:** `download_file_content` com o `id` (vem em base64) → decodifique para `revisoes.csv` numa pasta de trabalho, escreva o `spaced.py` ao lado e rode ali.

**Gravar a cópia.** O conector não substitui o conteúdo de um arquivo existente; então, depois de **todo** comando que grava:
1. `create_file` com `title: "revisoes.csv"`, `parentId: <id_subpasta>`, `textContent: <CSV inteiro>`, `contentMimeType: "text/csv"`, `disableConversionToGoogleType: true` (sem isso o Drive converte para Planilha);
2. `trash_file` no arquivo `revisoes.csv` **antigo** (o `id` anterior). Ir para a lixeira é reversível por 30 dias, e serve de histórico. Se o Drive recusar o envio para a lixeira, siga em frente e avise que há duas cópias com o mesmo nome; na leitura, use sempre a de `modifiedTime` mais recente.

Faça isso sem perguntar: manter o espelho é parte da skill. Não comente o upload na resposta, a menos que falhe.

### Sincronizar no início

Só com `csv_local`. Na primeira vez que precisar do CSV numa conversa, se local **e** Drive estiverem acessíveis, compare os dois conteúdos:
- iguais → siga;
- diferentes e o Drive tem `modifiedTime` mais novo que o `mtimeMs` local → houve gravação de fallback: copie o conteúdo do Drive para o local (`device_commit_files` ou escrita na pasta do Cowork) e diga em uma linha o que mudou (ex.: "trouxe do Drive 2 revisões marcadas ontem");
- diferentes e o local é mais novo → o upload anterior falhou ou o arquivo foi editado à mão: envie o local para o Drive (create + trash, como acima).

Se só o Drive estiver acessível, leia e grave nele; o local é atualizado na próxima sincronização.

### Comandos

| Comando | Uso |
|---|---|
| `add "assunto" [--materia M] [--notas N]` | Registra assunto novo, estágio 0, próxima revisão = amanhã |
| `due` | Lista tudo com `proxima_revisao <= hoje` (inclui atrasados), ordenado do mais atrasado ao mais recente |
| `done <id\|"assunto">` | Marca revisado hoje, avança estágio, recalcula próxima data (o ciclo é infinito, sempre gera uma próxima revisão) |
| `list [--todos]` | Lista ativos (ou tudo com `--todos`) |
| `snooze <id> <dias>` | Adia a próxima revisão |
| `remove <id>` | Remove a linha (única forma de encerrar o acompanhamento de um assunto) |
| `reset <id>` | Volta ao estágio 0 (usei quando o usuário disse que esqueceu completamente) |
| `set <id> [--materia M] [--assunto A] [--notas N]` | Corrige matéria, nome do assunto ou notas sem mexer nas datas |
| `due --csv` | Igual ao `due`, mas em CSV (id, assunto, materia, estagio, proxima_revisao, dias_atraso), para outras skills lerem |

A matéria importa para as outras skills de estudo (pasta de testes no Drive, nome do caderno no Tec Concursos). Ao registrar, se o usuário disser a matéria, passe `--materia`; se não disser, não pergunte.

## Como responder

### Registrar assunto novo

Gatilhos: "registra aí X", "estudei X hoje", "adiciona X pra revisar", ou simplesmente o usuário mandar um tópico solto no contexto de estudos.

Rode `add`. Confirme em uma linha: assunto, e a data da primeira revisão. Se o usuário mandar vários assuntos de uma vez, rode `add` para cada um e confirme em lista.

Não pergunte matéria nem notas — se ele não disse, deixe vazio.

### "O que tem para estudar hoje?"

Rode `due`. Responda como uma lista curta, agrupando por urgência:

```
Atrasados
- Derivadas parciais — venceu há 3 dias (revisão nº 3)

Para hoje
- Controle de constitucionalidade (revisão nº 1)
```

Se não houver nada, diga isso em uma linha e, se houver, mencione qual é a próxima data com algo agendado.

Nunca filtre só pela data de hoje: pendências de dias anteriores continuam aparecendo até serem marcadas como feitas.

### "Revisei X"

Rode `done`. Confirme em uma linha com a próxima data e o novo intervalo (ex.: "próxima revisão em 7 dias"). Como o ciclo é infinito, nunca diga que o assunto "terminou" — só que ele avançou de estágio.

Se o nome for ambíguo (mais de um assunto casa), liste os candidatos com id e pergunte qual.

Se o usuário disser que revisou vários, processe todos e confirme em lista.

### Status / histórico

Rode `list --todos` e apresente uma tabela markdown enxuta: assunto, estágio, próxima revisão, status.

## Princípios

- Nunca invente datas. O script é a fonte da verdade.
- Respostas curtas. O usuário quer saber o que estudar, não ler um relatório.
- Toda escrita no CSV passa pelo script, para o arquivo nunca corromper.
- Toda escrita termina com a cópia atualizada no Drive (local primeiro, Drive depois).
- Antes de responder qualquer coisa que dependa de "hoje", confirme a data real com `TZ={fuso} date +%F` no bash.
- Quando outra skill (ex.: `revisao-do-dia`) pedir as pendências, entregue a saída de `due --csv` e siga as mesmas regras de acesso e sincronização.
- Nenhum caminho, pasta ou fuso do usuário fica escrito nesta skill: tudo vem da configuração.
- O ciclo é infinito por design: nunca marque nem sugira que um assunto "concluiu" as revisões.

## Código do script

Salve como `spaced.py` na mesma pasta do `revisoes.csv`.

```python
#!/usr/bin/env python3
"""Revisao espacada simples baseada em CSV, com ciclo infinito de revisoes."""
import csv, os, sys, argparse
from datetime import date, timedelta

CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "revisoes.csv")
FIELDS = ["id","assunto","materia","data_registro","estagio",
          "ultima_revisao","proxima_revisao","status","notas"]

# Intervalos dos primeiros estagios (variavel INTERVALOS, ex.: "1,3,7,14,30");
# depois disso, cada novo estagio dobra o intervalo anterior, indefinidamente.
def _intervalos():
    try:
        v = [int(x) for x in os.environ.get("INTERVALOS", "").split(",") if x.strip()]
        if v and all(x > 0 for x in v):
            return v
    except ValueError:
        pass
    return [1, 3, 7, 14, 30]


INTERVALOS_BASE = _intervalos()


def intervalo(estagio: int) -> int:
    """Dias ate a proxima revisao para um dado estagio (0-indexado)."""
    if estagio < len(INTERVALOS_BASE):
        return INTERVALOS_BASE[estagio]
    extras = estagio - len(INTERVALOS_BASE) + 1
    return INTERVALOS_BASE[-1] * (2 ** extras)


def hoje():
    # Usa o fuso da variavel TZ (o da configuracao do usuario); a nuvem roda
    # em UTC e "viraria o dia" a noite se TZ nao for passado.
    tz = os.environ.get("TZ")
    if tz:
        try:
            from datetime import datetime
            from zoneinfo import ZoneInfo
            return datetime.now(ZoneInfo(tz)).date()
        except Exception:
            pass
    return date.today()


def parse(d):
    return date.fromisoformat(d) if d else None


def load():
    if not os.path.exists(CSV):
        return []
    with open(CSV, newline="", encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if r.get("id")]


def save(rows):
    os.makedirs(os.path.dirname(CSV), exist_ok=True)
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in FIELDS})


def next_id(rows):
    return str(max([int(r["id"]) for r in rows], default=0) + 1)


def find(rows, key):
    key = str(key).strip()
    exact = [r for r in rows if r["id"] == key]
    if exact:
        return exact
    low = key.lower()
    return [r for r in rows if low in r["assunto"].lower()]


def fmt(r):
    est = int(r["estagio"])
    prox = r["proxima_revisao"] or "-"
    atraso = ""
    p = parse(r["proxima_revisao"])
    if p:
        d = (hoje() - p).days
        if d > 0:
            atraso = f" | ATRASADO {d}d"
        elif d == 0:
            atraso = " | HOJE"
    return (f'[{r["id"]}] {r["assunto"]}'
            f'{" (" + r["materia"] + ")" if r["materia"] else ""}'
            f' | revisao no {est + 1}'
            f' | proxima: {prox}{atraso} | {r["status"]}')


def cmd_add(a):
    rows = load()
    r = {
        "id": next_id(rows),
        "assunto": a.assunto,
        "materia": a.materia or "",
        "data_registro": hoje().isoformat(),
        "estagio": "0",
        "ultima_revisao": "",
        "proxima_revisao": (hoje() + timedelta(days=intervalo(0))).isoformat(),
        "status": "ativo",
        "notas": a.notas or "",
    }
    rows.append(r)
    save(rows)
    print("Registrado:")
    print(fmt(r))


def cmd_due(a):
    rows = [r for r in load()
            if r["status"] == "ativo" and r["proxima_revisao"]
            and parse(r["proxima_revisao"]) <= hoje()]
    rows.sort(key=lambda r: r["proxima_revisao"])
    if a.csv:
        w = csv.writer(sys.stdout)
        w.writerow(["id", "assunto", "materia", "estagio", "proxima_revisao", "dias_atraso"])
        for r in rows:
            w.writerow([r["id"], r["assunto"], r["materia"], r["estagio"], r["proxima_revisao"],
                        (hoje() - parse(r["proxima_revisao"])).days])
        return
    if not rows:
        print("Nada pendente hoje.")
        ativos = [r for r in load() if r["status"] == "ativo" and r["proxima_revisao"]]
        if ativos:
            prox = min(r["proxima_revisao"] for r in ativos)
            print(f"Proxima revisao agendada: {prox}")
        return
    for r in rows:
        print(fmt(r))


def cmd_done(a):
    rows = load()
    m = find(rows, a.alvo)
    if not m:
        print(f"Nao encontrei: {a.alvo}")
        return
    if len(m) > 1:
        print("Ambiguo, escolha o id:")
        for r in m:
            print(fmt(r))
        return
    r = m[0]
    est = int(r["estagio"]) + 1
    r["estagio"] = str(est)
    r["ultima_revisao"] = hoje().isoformat()
    r["status"] = "ativo"
    r["proxima_revisao"] = (hoje() + timedelta(days=intervalo(est))).isoformat()
    save(rows)
    print("Atualizado:")
    print(fmt(r))


def cmd_list(a):
    rows = load()
    if not a.todos:
        rows = [r for r in rows if r["status"] == "ativo"]
    rows.sort(key=lambda r: (r["proxima_revisao"] or "9999-99-99"))
    if not rows:
        print("Nenhum assunto registrado.")
        return
    for r in rows:
        print(fmt(r))


def cmd_snooze(a):
    rows = load()
    m = find(rows, a.alvo)
    if len(m) != 1:
        print("Alvo nao encontrado ou ambiguo.")
        for r in m:
            print(fmt(r))
        return
    r = m[0]
    base = parse(r["proxima_revisao"]) or hoje()
    r["proxima_revisao"] = (max(base, hoje()) + timedelta(days=a.dias)).isoformat()
    save(rows)
    print(fmt(r))


def cmd_remove(a):
    rows = load()
    m = find(rows, a.alvo)
    if len(m) != 1:
        print("Alvo nao encontrado ou ambiguo.")
        for r in m:
            print(fmt(r))
        return
    rows = [r for r in rows if r is not m[0]]
    save(rows)
    print(f'Removido: {m[0]["assunto"]}')


def cmd_reset(a):
    rows = load()
    m = find(rows, a.alvo)
    if len(m) != 1:
        print("Alvo nao encontrado ou ambiguo.")
        for r in m:
            print(fmt(r))
        return
    r = m[0]
    r["estagio"] = "0"
    r["status"] = "ativo"
    r["proxima_revisao"] = (hoje() + timedelta(days=intervalo(0))).isoformat()
    save(rows)
    print(fmt(r))


def cmd_set(a):
    rows = load()
    m = find(rows, a.alvo)
    if len(m) != 1:
        print("Alvo nao encontrado ou ambiguo.")
        for r in m:
            print(fmt(r))
        return
    r = m[0]
    for campo in ("materia", "assunto", "notas"):
        v = getattr(a, campo)
        if v is not None:
            r[campo] = v
    save(rows)
    print("Atualizado:")
    print(fmt(r))


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("add"); s.add_argument("assunto")
    s.add_argument("--materia"); s.add_argument("--notas"); s.set_defaults(f=cmd_add)

    s = sub.add_parser("due"); s.add_argument("--csv", action="store_true")
    s.set_defaults(f=cmd_due)

    s = sub.add_parser("done"); s.add_argument("alvo"); s.set_defaults(f=cmd_done)

    s = sub.add_parser("list"); s.add_argument("--todos", action="store_true")
    s.set_defaults(f=cmd_list)

    s = sub.add_parser("snooze"); s.add_argument("alvo")
    s.add_argument("dias", type=int); s.set_defaults(f=cmd_snooze)

    s = sub.add_parser("remove"); s.add_argument("alvo"); s.set_defaults(f=cmd_remove)

    s = sub.add_parser("reset"); s.add_argument("alvo"); s.set_defaults(f=cmd_reset)

    s = sub.add_parser("set"); s.add_argument("alvo"); s.add_argument("--materia")
    s.add_argument("--assunto"); s.add_argument("--notas"); s.set_defaults(f=cmd_set)

    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
```