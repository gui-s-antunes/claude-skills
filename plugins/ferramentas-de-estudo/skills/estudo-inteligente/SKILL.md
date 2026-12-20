---
name: "estudo-inteligente"
description: "Sistema de estudo inteligente com aprendizado espaçado que orquestra NotebookLM (via notebooklm-py, executado no Windows do usuário através de um bridge PowerShell) e Anki. Cria projetos de estudo (concursos, certificações, qualquer aprendizado), verticaliza o edital ou sumário em um mapa de tópicos, organiza PDFs por tópico no NotebookLM, gera resumos/quizzes/flashcards/podcasts/slides, importa flashcards no Anki com tags por tópico, conduz sessões de \"modo aluno\" (técnica de Feynman) e mantém um mapa de progresso persistente. Use esta skill sempre que o usuário mencionar estudar para concurso, criar um projeto de estudos, verticalizar edital, gerar material de estudo a partir de PDFs, revisar por aprendizado espaçado, \"modo aluno\", ou quiser saber o que estudar hoje / qual seu progresso nos estudos."
---

# Estudo Inteligente — NotebookLM + Anki + Modo Aluno

Skill que orquestra um sistema de estudo com aprendizado espaçado. O NotebookLM faz a síntese pesada (fundamentada nos PDFs do usuário, com citações); o Anki gerencia a revisão espaçada (FSRS); o Claude orquestra, conduz o modo aluno e mantém o mapa de progresso.

**Princípio central:** todo artefato (fonte, flashcard, sessão, anotação) é amarrado a um **tópico do mapa** do projeto. O usuário sempre sabe exatamente qual assunto está estudando — e com os `termos_busca` do tópico, consegue praticar questões de forma independente em plataformas externas (QConcursos, TEC, etc.). Questões de prova NÃO fazem parte desta skill.

## Arquitetura de execução — LEIA PRIMEIRO

O sandbox Linux do Claude **não tem acesso de rede ao NotebookLM** (proxy bloqueia `notebooklm.google.com`). Portanto, **NENHUM comando `notebooklm` funciona no bash do sandbox** — todos são executados no Windows do usuário através do **bridge PowerShell** descrito abaixo. Nunca tente rodar `notebooklm` diretamente no bash; nunca peça ao usuário para colar comandos no PowerShell manualmente — enfileire pelo bridge.

O AnkiConnect (`http://localhost:8765`) também roda na máquina do usuário; se `curl http://localhost:8765` do sandbox não alcançar, rodar as chamadas AnkiConnect também via bridge (modo `anki` abaixo).

## Pré-requisitos

1. **Pasta do projeto conectada ao Cowork.** A raiz `~/estudo-inteligente/` (ou equivalente) precisa estar conectada como pasta de trabalho — é por ela que o bridge troca arquivos. Se nenhuma pasta estiver conectada, solicitar com `mcp__cowork__request_cowork_directory` antes de qualquer fluxo.
2. **Bridge configurado e runner ativo** (ver seção Bridge). Verificar o heartbeat antes de qualquer comando NotebookLM.
3. **notebooklm-py** instalado e autenticado **no Windows do usuário**. Verificar via bridge com `{"args":["auth","check","--test","--json"]}` — esperar `"status": "ok"` no stdout do resultado. Se não instalado: instruir o usuário a rodar `uv tool install "notebooklm-py[browser]"` e `notebooklm login` (o login abre navegador, precisa ser manual). Se auth expirou: enfileirar `{"args":["auth","refresh"]}`.
4. **Anki desktop** aberto com **AnkiConnect** (ID: 2055492159) — necessário apenas para fluxos de flashcards.

Se um pré-requisito faltar, instruir o usuário e não avançar no fluxo que depende dele.

## Bridge PowerShell (execução no Windows)

### Estrutura

```
<raiz-conectada>/                # ex: ~/estudo-inteligente/ (pasta conectada no Cowork)
├── .bridge/
│   ├── runner.ps1               # executor (conteúdo abaixo)
│   ├── runner.alive             # heartbeat (timestamp, atualizado a cada ~2s)
│   ├── pending/                 # comandos enfileirados pelo Claude: <id>.json
│   └── done/                    # resultados: <id>.result.json
├── Iniciar-Runner.bat           # atalho de 2 cliques para o usuário
├── projetos.json
└── <slug-do-projeto>/ ...
```

### Protocolo

O Claude escreve `pending/<id>.json` (id único: `AAAAMMDD-HHMMSS-<rand>`):

```json
{
  "args": ["generate", "flashcards", "--quantity", "more", "apenas sobre Controle de constitucionalidade", "--wait"],
  "cwd": "concurso-xxxx",
  "timeout_s": 900
}
```

- `args`: lista de argumentos passados ao `notebooklm` (sem parsing de shell — argumentos com espaços são seguros). Opcionalmente `"tool": "anki"` com `"payload": {...}` para o runner fazer POST em `http://localhost:8765` (fallback quando AnkiConnect não é alcançável do sandbox).
- `cwd`: relativo à raiz conectada (importante para `download`, que grava no diretório corrente). Omitir = raiz.
- `timeout_s`: padrão 600; usar 1200 para `generate audio`.

O runner executa e grava `done/<id>.result.json` com `id`, `exit_code`, `stdout`, `stderr`, `started_at`, `finished_at`, apagando o pending. `exit_code: -2` = timeout.

**Escrever o JSON sempre via python3 (`json.dump`, `ensure_ascii=False`)** — nunca montar JSON com echo/heredoc, para não quebrar aspas em prompts.

### Verificar runner ativo (antes de cada lote de comandos)

```bash
B=/sessions/<mount>/…/.bridge   # caminho do .bridge via mount do sandbox
A=$(date -r "$B/runner.alive" +%s 2>/dev/null || echo 0); N=$(date +%s)
[ $((N-A)) -lt 15 ] && echo ATIVO || echo OFFLINE
```

Se OFFLINE: pedir ao usuário para dar dois cliques em `Iniciar-Runner.bat` na raiz da pasta de estudos (modo escolhido pelo usuário: início manual por sessão). Não enfileirar comandos com o runner offline.

### Aguardar resultado

Cada chamada bash tem limite de 45s, mas gerações com `--wait` levam minutos. Padrão: loop curto e repetir a chamada quantas vezes for preciso, informando progresso ao usuário.

```bash
for i in $(seq 1 12); do [ -f "$B/done/$ID.result.json" ] && cat "$B/done/$ID.result.json" && break; sleep 3; done
```

Repetir até aparecer ou até estourar o `timeout_s` combinado (o runner sempre grava resultado, mesmo em timeout). Uma geração por vez — nunca enfileirar gerações em paralelo (rate limit do NotebookLM).

### Setup (primeira vez, ou se `.bridge/` não existir)

1. Criar `.bridge/`, `.bridge/pending/`, `.bridge/done/` na raiz conectada.
2. Escrever `.bridge/runner.ps1` com exatamente o conteúdo abaixo.
3. Escrever `Iniciar-Runner.bat` na raiz:
   ```bat
   @echo off
   powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0.bridge\runner.ps1"
   pause
   ```
4. Pedir ao usuário para dar dois cliques em `Iniciar-Runner.bat`, aguardar heartbeat e testar com `{"args":["auth","check","--test","--json"]}`.

### runner.ps1

```powershell
# runner.ps1 - bridge da skill estudo-inteligente
# Executa APENAS comandos notebooklm (e chamadas AnkiConnect) enfileirados em .bridge/pending
$ErrorActionPreference = "Continue"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$bridge  = $PSScriptRoot
$root    = Split-Path -Parent $bridge
$pending = Join-Path $bridge "pending"
$done    = Join-Path $bridge "done"
New-Item -ItemType Directory -Force -Path $pending, $done | Out-Null

$nlm = (Get-Command notebooklm -ErrorAction SilentlyContinue).Source
if (-not $nlm) {
  Write-Host "ERRO: 'notebooklm' nao encontrado no PATH."
  Write-Host "Instale com: uv tool install `"notebooklm-py[browser]`"  e depois: notebooklm login"
  exit 1
}
Write-Host "Runner ativo. Raiz: $root"
Write-Host "notebooklm: $nlm"
Write-Host "Deixe esta janela aberta durante a sessao de estudo. Ctrl+C para sair."

while ($true) {
  (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ") |
    Set-Content -Path (Join-Path $bridge "runner.alive") -Encoding ASCII
  Get-ChildItem $pending -Filter *.json -ErrorAction SilentlyContinue | Sort-Object Name | ForEach-Object {
    $file = $_
    $res = @{ id = $file.BaseName; exit_code = -1; stdout = ""; stderr = "";
              started_at = (Get-Date).ToString("s"); finished_at = "" }
    $cmd = $null
    try { $cmd = Get-Content $file.FullName -Raw -Encoding UTF8 | ConvertFrom-Json } catch {}
    if ($null -eq $cmd) {
      $res.stderr = "JSON invalido"
    }
    elseif ($cmd.tool -eq "anki") {
      try {
        $body = $cmd.payload | ConvertTo-Json -Depth 10
        $r = Invoke-RestMethod -Uri "http://localhost:8765" -Method Post -Body $body -ContentType "application/json"
        $res.stdout = ($r | ConvertTo-Json -Depth 10); $res.exit_code = 0
      } catch { $res.stderr = "AnkiConnect: $($_.Exception.Message)" }
    }
    elseif ($cmd.args) {
      $wd = $root
      if ($cmd.cwd) {
        $try = [System.IO.Path]::GetFullPath((Join-Path $root $cmd.cwd))
        if ($try.StartsWith($root, [System.StringComparison]::OrdinalIgnoreCase)) { $wd = $try }
      }
      $timeout = 600; if ($cmd.timeout_s) { $timeout = [int]$cmd.timeout_s }
      $quoted = @($cmd.args) | ForEach-Object { '"' + ($_ -replace '"', '\"') + '"' }
      $outF = Join-Path $env:TEMP ("nlm-" + $file.BaseName + ".out")
      $errF = Join-Path $env:TEMP ("nlm-" + $file.BaseName + ".err")
      Write-Host ("[{0}] notebooklm {1}" -f (Get-Date -Format "HH:mm:ss"), (@($cmd.args) -join " "))
      $p = Start-Process -FilePath $nlm -ArgumentList ($quoted -join " ") -WorkingDirectory $wd `
             -NoNewWindow -PassThru -RedirectStandardOutput $outF -RedirectStandardError $errF
      if (-not $p.WaitForExit($timeout * 1000)) {
        try { $p.Kill() } catch {}
        $res.exit_code = -2; $res.stderr = "TIMEOUT apos $timeout s. "
      } else { $res.exit_code = $p.ExitCode }
      Start-Sleep -Milliseconds 300
      if (Test-Path $outF) { $res.stdout  = [string](Get-Content $outF -Raw -Encoding UTF8); Remove-Item $outF -Force }
      if (Test-Path $errF) { $res.stderr += [string](Get-Content $errF -Raw -Encoding UTF8); Remove-Item $errF -Force }
    }
    else { $res.stderr = "comando sem 'args'" }
    $res.finished_at = (Get-Date).ToString("s")
    $res | ConvertTo-Json -Depth 5 | Set-Content -Path (Join-Path $done ($file.BaseName + ".result.json")) -Encoding UTF8
    Remove-Item $file.FullName -Force
  }
  Start-Sleep -Seconds 2
}
```

Segurança do runner: só executa o binário `notebooklm` (caminho resolvido no início) e POSTs ao AnkiConnect local; `cwd` é confinado à raiz do projeto; nenhum comando arbitrário é aceito. Não modificar isso.

Limpeza: ao final de uma sessão, apagar resultados antigos de `done/` (manter os do dia).

## Estrutura de arquivos

```
<raiz-conectada>/                      # ex: ~/estudo-inteligente/
├── .bridge/                           # bridge (ver acima)
├── Iniciar-Runner.bat
├── projetos.json                      # índice de projetos
└── <slug-do-projeto>/
    ├── estado.json                    # mapa de tópicos + progresso (fonte de verdade)
    ├── materiais/                     # PDFs originais organizados
    └── artefatos/                     # downloads do NotebookLM (resumos, slides, podcasts...)
```

## Schema do estado (`estado.json`)

```json
{
  "projeto": "Concurso XXXX",
  "slug": "concurso-xxxx",
  "criado_em": "2026-07-14",
  "objetivo": "concurso",
  "data_alvo": "2026-11-08",
  "disciplinas": {
    "direito-constitucional": {
      "nome": "Direito Constitucional",
      "notebook_id": "abc123",
      "anki_deck": "ConcursoXXXX::DirConst",
      "topicos": {
        "dc-04": {
          "nome": "Controle de constitucionalidade",
          "termos_busca": ["controle concentrado", "controle difuso", "ADI ADC ADPF"],
          "status": "revisando",
          "fontes_nlm": [
            {
              "source_id": "src_1",
              "arquivo": "aula-07-controle_p01-38.pdf",
              "original": "aula-07-controle.pdf",
              "paginas_no_original": "1-38",
              "label": "dc-04",
              "leitura": { "status": "parcial", "pagina_atual": 22, "total_paginas": 38, "atualizado_em": "2026-07-13" }
            }
          ],
          "anki_tag": "concurso-xxxx::dir-const::dc-04",
          "artefatos": {
            "resumo": "artefatos/dc-04-resumo.md",
            "flashcards": { "gerado_em": "2026-07-12", "importados_anki": 24 },
            "quiz": "artefatos/dc-04-quiz.md",
            "podcast": "artefatos/dc-04-podcast.mp3",
            "slides": "artefatos/dc-04-slides.pdf"
          },
          "modo_aluno": [
            { "data": "2026-07-13", "nota": 7, "lacunas": ["efeito repristinatório", "modulação de efeitos"] }
          ],
          "autoavaliacao_externa": { "nota": "mediano", "data": "2026-07-10" },
          "atualizado_em": "2026-07-13"
        }
      }
    }
  }
}
```

Valores de `status` por tópico: `"nao-iniciado"` | `"estudando"` | `"revisando"` | `"dominado"`.
Regras de transição: `estudando` ao adicionar a primeira fonte; `revisando` após a primeira geração de flashcards importados; `dominado` apenas quando modo aluno ≥ 8 E autoavaliação externa = "bem" (se existir) — nunca marcar `dominado` automaticamente sem uma sessão de modo aluno.

**Salvar o `estado.json` após CADA operação que o modifique**, nunca apenas ao final da sessão.

## Fluxos

A skill tem 6 fluxos. Identificar qual o usuário quer a partir do pedido; se ambíguo, perguntar. **Todos os comandos `notebooklm` mostrados abaixo são executados via bridge** (JSON com `args`), nunca direto no bash.

### Fluxo 1 — Criar projeto (verticalização)

1. Perguntar: nome do projeto, objetivo (concurso, certificação, disciplina, outro), data alvo (opcional).
2. Pedir o documento estruturante: edital (concurso), sumário/ementa (curso), ou roadmap. Se não houver, construir o mapa a partir dos sumários dos próprios PDFs de material.
3. Extrair a hierarquia disciplina → tópicos. Gerar para cada tópico: `id` curto, `nome`, `termos_busca` (sinônimos e variações de como o assunto aparece em provas/plataformas/livros).
4. **Mostrar o mapa ao usuário para validação antes de salvar** — verticalização errada contamina todo o resto.
5. Criar um notebook no NotebookLM **por disciplina** — via bridge: `{"args":["create","ConcursoXXXX - Direito Constitucional"]}`. Guardar o `notebook_id` (extrair do stdout do resultado) no estado. (Limite de fontes por notebook depende do tier da conta Google — se uma disciplina for muito grande, dividir em dois notebooks e registrar ambos.)
6. Salvar `estado.json` e registrar o projeto em `projetos.json`.

### Fluxo 2 — Adicionar material

1. Perguntar (ou inferir do nome do arquivo) a qual disciplina e tópico(s) o PDF pertence. Se não bater com nenhum tópico existente, propor criar um novo nó no mapa.
2. **Fatiar PDFs grandes.** Se o PDF cobre mais de um tópico ou tem mais de ~50 páginas, extrair o sumário/estrutura, propor ao usuário um plano de corte alinhado aos tópicos do mapa (capítulo/seção → tópico) e dividir localmente com pypdf (isso roda no sandbox normalmente — só `notebooklm` precisa do bridge). Cada pedaço vira uma fonte independente, nomeada `<original>_pNN-NN.pdf`, com `paginas_no_original` registrado. **A unidade de fonte deve coincidir com a unidade de estudo** — é isso que permite gerar artefatos apenas do que já foi estudado, já que o NotebookLM não filtra por página com confiabilidade.
3. Copiar o(s) PDF(s) para `materiais/` do projeto (pasta conectada — o runner enxerga os mesmos arquivos) e adicionar como fonte, via bridge com `cwd` do projeto:
   - `{"args":["use","<notebook_id>"], "cwd":"<slug>"}`
   - `{"args":["source","add","./materiais/aula-07-controle_p01-38.pdf"], "cwd":"<slug>"}`
4. Aplicar o label do tópico à fonte (source labels do notebooklm-py) e registrar em `fontes_nlm`: `source_id`, label, `paginas_no_original` e o bloco `leitura` iniciado com `status: "nao-iniciada"`, `pagina_atual: 0` e `total_paginas` do pedaço.
5. Atualizar `status` do tópico para `estudando` se era `nao-iniciado`. Salvar estado.
6. Perguntar se o usuário já quer gerar artefatos para o tópico (Fluxo 3).

### Fluxo 3 — Gerar artefatos de um tópico

Sempre direcionar a geração ao tópico específico, citando o nome do tópico e restringindo às fontes com o label correspondente no prompt de geração.

**Regra de leitura:** gerar artefatos completos apenas a partir de fontes com `leitura.status = "concluida"`. Se todas as fontes do tópico estão parciais, avisar o usuário e oferecer: (a) gerar um artefato **parcial** restringindo o prompt à seção lida (ex: "apenas os capítulos 1 e 2"), marcado como `"parcial": true` em `artefatos` para regeneração futura, ou (b) aguardar a conclusão da leitura. Nunca gerar flashcards de conteúdo que o usuário ainda não estudou — isso quebra o aprendizado espaçado (cards de matéria não vista viram "erros" falsos no Anki).

1. Perguntar quais artefatos gerar (padrão sugerido: resumo + flashcards; opcionais: quiz, podcast, slides).
2. Gerar e baixar via bridge, **uma geração por vez** (aguardar o resultado de cada uma antes de enfileirar a próxima; usar `--wait`; `cwd` = slug do projeto para os downloads caírem em `artefatos/`):
   - `{"args":["generate","report","--format","study-guide","apenas sobre <tópico>","--wait"], "cwd":"<slug>", "timeout_s":900}`
   - `{"args":["download","report","./artefatos/<id>-resumo.md"], "cwd":"<slug>"}`
   - `{"args":["generate","flashcards","--quantity","more","apenas sobre <tópico>","--wait"], "cwd":"<slug>", "timeout_s":900}`
   - `{"args":["download","flashcards","--format","json","./artefatos/<id>-flashcards.json"], "cwd":"<slug>"}`
   - opcionais: quiz (`--difficulty hard`), audio (`timeout_s: 1200`), slide-deck — mesmo padrão.
3. Se gerou flashcards, seguir imediatamente para o Fluxo 4.
4. Registrar caminhos em `artefatos` do tópico. Salvar estado.

### Fluxo 4 — Importar flashcards no Anki

1. Ler o JSON de flashcards baixado (está na pasta conectada, legível direto pelo Claude).
2. Revisar os cards antes de importar: descartar cards triviais ou duplicados do que já existe na tag; mostrar ao usuário a lista final para aprovação rápida.
3. Criar o deck da disciplina se não existir e adicionar cada card com a tag do tópico via AnkiConnect (`allowDuplicate: False` para idempotência). Tentar primeiro `http://localhost:8765` do sandbox; se inacessível, usar o bridge com `{"tool":"anki","payload":{...}}`.
   - Deck: valor de `anki_deck` da disciplina
   - Tags: `anki_tag` do tópico
4. Atualizar `flashcards.importados_anki` no estado, `status` do tópico para `revisando` se era `estudando`. Salvar estado.

### Fluxo 5 — Modo aluno (técnica de Feynman)

O usuário "leciona" um tópico e o Claude avalia contra o material.

1. Perguntar o tópico (ou sugerir com base no mapa: tópicos `estudando`/`revisando` sem sessão recente).
2. Carregar o resumo do tópico de `artefatos/` como gabarito de referência.
3. Convidar o usuário a explicar o assunto como se estivesse dando aula (pode usar os slides/resumo como apoio). Não interromper; fazer no máximo perguntas de aprofundamento ao final de cada bloco.
4. Ao final, avaliar comparando com o material:
   - O que foi dito corretamente;
   - **Lacunas** — o que o material cobre e não foi mencionado;
   - Imprecisões — em caso de dúvida sobre um ponto específico, verificar contra as fontes via bridge: `{"args":["ask","O material afirma X sobre <tópico>? Responda com citação."], "cwd":"<slug>"}`
5. Atribuir nota 0–10 (critério: cobertura das ideias centrais do resumo + precisão) e registrar em `modo_aluno` com as lacunas listadas.
6. Oferecer transformar as lacunas em novos cards no Anki (Fluxo 4) — este é o fechamento do ciclo.
7. Salvar estado. Encerrar informando os `termos_busca` do tópico: *"Para praticar por conta própria, filtre questões/exercícios por: [termos]."*

### Fluxo 6 — Sessão de estudo / progresso ("o que estudo hoje?")

1. Carregar o estado e, se o Anki estiver disponível, consultar via AnkiConnect os cards vencidos e a taxa de erro por tag.
2. Perguntar se o usuário praticou algo em plataforma externa desde a última sessão; se sim, registrar `autoavaliacao_externa` (`bem`/`mediano`/`mal`) no(s) tópico(s).
3. **Atualizar leituras:** se houver fontes com `leitura.status = "parcial"`, perguntar se avançou e até qual página; atualizar `pagina_atual` (e `status: "concluida"` quando terminar — nesse caso oferecer o Fluxo 3 para o pedaço concluído).
4. Propor o plano do dia priorizando nesta ordem:
   1. Revisões vencidas no Anki;
   2. **Leituras em andamento** — retomar fontes parciais de onde parou ("continuar aula-07 da página 22"); nunca abrir uma leitura nova enquanto houver parcial no mesmo tópico;
   3. Tópicos com autoavaliação externa `mal` ou modo aluno < 6;
   4. Tópicos `estudando` sem modo aluno há mais de 7 dias;
   5. Próximo tópico `nao-iniciado` na ordem do mapa.
5. Exibir o panorama do projeto:
   ```
   📊 Concurso XXXX — 34% do mapa coberto
   - Dominados: 5 | Revisando: 8 | Estudando: 4 | Não iniciados: 21
   - Anki: 42 cards vencidos hoje
   - Leitura em andamento: aula-07 (pág. 22/38) — Controle de constitucionalidade
   - Atenção: "Controle de constitucionalidade" (autoavaliação: mal, 10/07)

   📌 Plano de hoje: [proposta]
   ```

## Tratamento de erros

- **Runner offline (heartbeat ausente ou > 15s):** pedir ao usuário para dar dois cliques em `Iniciar-Runner.bat`; aguardar heartbeat antes de enfileirar. Se o .bat/runner.ps1 não existirem, refazer o setup do bridge.
- **Resultado com `stderr` contendo "notebooklm nao encontrado":** instruir instalação no Windows (`uv tool install "notebooklm-py[browser]"` + `notebooklm login`).
- **`auth check` falha:** enfileirar `{"args":["auth","refresh"]}`; se persistir, o usuário precisa rodar `notebooklm login` manualmente (abre navegador). Não executar gerações com auth quebrada.
- **`exit_code: -2` (timeout do runner):** para gerações, aguardar 1 min e tentar 1 vez com `timeout_s` maior; se falhar de novo, registrar pendência no tópico e seguir — nunca travar a sessão inteira.
- **Rate limit / geração falha:** aguardar e tentar 1 vez; se falhar de novo, registrar pendência no tópico e seguir.
- **AnkiConnect offline (direto e via bridge):** concluir o restante do fluxo e deixar os flashcards em JSON com aviso de importação pendente (registrar no estado).
- **APIs do NotebookLM mudaram (biblioteca não oficial):** avisar o usuário e sugerir `uv tool upgrade notebooklm-py` (no Windows).
- **`estado.json` corrompido:** nunca sobrescrever; salvar cópia `.bak` e pedir orientação ao usuário.

## Notas importantes

- Nunca gerar artefatos "da disciplina inteira" — sempre por tópico, para manter a rastreabilidade do mapa.
- O NotebookLM indexa a fonte inteira e não restringe por página com confiabilidade — por isso o fatiamento na ingestão é a abordagem principal, e prompts "apenas até a página X" são apenas paliativo para artefatos parciais.
- Idempotência em tudo: reprocessar um tópico não pode duplicar fontes, cards ou artefatos. IDs de comandos do bridge são únicos; antes de reenfileirar, conferir se já há resultado em `done/`.
- Espaçar gerações no NotebookLM (uma por vez) para não bater em rate limits.
- Uso pessoal: respeitar os termos das plataformas; a biblioteca notebooklm-py é não oficial e pode quebrar sem aviso.
- Se o usuário pedir para "arquivar" ou "recomeçar" um projeto, confirmar antes de qualquer exclusão.

