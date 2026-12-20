---
name: "agenda-do-dia"
description: "Captura tarefas ditadas ou escritas em linguagem natural, estima a duração de cada uma, aloca em horários concretos do dia respeitando a rotina fixa e a energia do usuário, publica o plano no Google Calendar e dispara notificações no Windows antes de cada bloco. Use sempre que o usuário mandar uma tarefa solta (\"preciso fazer X\", \"tenho que ligar pro Y\"), pedir para organizar/planejar o dia, perguntar \"o que eu faço agora?\", avisar que atrasou ou terminou algo, quiser replanejar a tarde, fechar o dia / fazer retrospectiva, ou mencionar agenda, blocos, time-boxing e backlog de tarefas pessoais."
---

# Agenda do Dia — captura, estimativa, alocação e lembretes

Sistema de time-boxing pessoal. O usuário joga tarefas em linguagem natural (texto ou áudio transcrito); a skill estima duração, encaixa em horários concretos do dia respeitando a rotina fixa, publica no Google Calendar e dispara toast no Windows antes de cada bloco.

**Princípio central:** o dia tem um número finito de minutos. A skill nunca "empurra" tarefa que não cabe — ela mostra explicitamente o que ficou de fora e devolve a decisão ao usuário.

## Pasta de dados

A pasta `agenda-do-dia` fica no computador do usuário, dentro de uma pasta conectada à sessão. Para achá-la:

1. Procure `agenda-do-dia/perfil.md` nas pastas já conectadas (no Cowork, as montadas no sandbox; numa sessão na nuvem ligada ao computador, as de `get_device_info` / `device_list_dir`).
2. Não achou: pergunte uma vez onde guardar, sugerindo `Documentos\Claude\Skills\agenda-do-dia`, e peça acesso à pasta-mãe (`mcp__cowork__request_cowork_directory` no Cowork; `device_request_folder_access` na nuvem). Se a pasta não tiver `perfil.md`, é a primeira execução: siga o Fluxo 6.

Usar Read/Write/Edit com o caminho que a sessão enxerga; bash só para cálculos e manipulação em lote. Nenhum caminho do usuário fica escrito nesta skill.

```
agenda-do-dia/
├── perfil.md              # rotina fixa + preferências (fonte de verdade das janelas)
├── backlog.json           # tarefas capturadas, agendadas ou não
├── agenda-hoje.json       # plano do dia — LIDO PELO NOTIFICADOR, schema abaixo
├── agenda-hoje.md         # mesma coisa, legível pra humano
├── calibracao.json        # histórico estimado vs. real
├── historico/AAAA-MM-DD.json
├── Instalar-Notificador.bat
├── Testar-Notificacao.bat
└── .notificador/
    ├── notificador.ps1    # loop de 20s, dispara toasts
    ├── iniciar-oculto.vbs
    ├── teste-toast.ps1
    ├── notificador.alive  # heartbeat
    └── disparados.json
```

## Schemas

### `agenda-hoje.json` — contrato com o notificador (não mudar campos sem atualizar o `.ps1`)

```json
{
  "data": "2026-08-02",
  "gerado_em": "2026-08-02T08:40:00",
  "calendario_id": "primary",
  "blocos": [
    {
      "id": "b1",
      "titulo": "Relatório do cliente X — parte 1",
      "detalhe": "Levantar dados e montar o esqueleto",
      "inicio": "09:00",
      "fim": "10:30",
      "tipo": "tarefa",
      "tarefa_id": "t-20260802-01",
      "lembrete_min": 5,
      "avisar_fim": false,
      "silencioso": false,
      "nota": "MIT do dia",
      "gcal_event_id": null
    }
  ],
  "nao_couberam": ["t-20260802-07"]
}
```

- `tipo`: `tarefa` | `fixo` | `pausa` | `buffer` | `varredura` | `refeicao`.
- `lembrete_min`: 0 desliga o aviso de aproximação. Padrão 5; use 15 para compromissos que exigem deslocamento.
- `silencioso: true` para blocos que não devem notificar (pausas, buffer).
- `avisar_fim: true` só em blocos com risco de estourar (foco profundo, tarefas divertidas).
- O notificador só age se `data` == hoje. Ele ignora avisos com mais de 8 minutos de atraso e nunca repete o mesmo aviso.

### `backlog.json`

```json
{
  "atualizado_em": "2026-08-02T08:40:00",
  "tarefas": [
    {
      "id": "t-20260802-01",
      "titulo": "Escrever relatório do cliente X",
      "categoria": "trabalho-foco",
      "duracao_min": 90,
      "duracao_origem": "informada|estimada|calibrada",
      "confianca": "alta|media|baixa",
      "energia": "alta|media|baixa",
      "contexto": "computador|telefone|rua|casa|qualquer",
      "prazo": "2026-08-05",
      "hora_fixa": null,
      "prioridade": "mit|normal|quando-der",
      "divisivel": true,
      "depende_de": [],
      "status": "pendente|agendada|feita|adiada|cancelada",
      "criada_em": "2026-08-02T08:12:00",
      "notas": ""
    }
  ]
}
```

Categorias sugeridas (reutilizar sempre as mesmas — é o que faz a calibração funcionar): `trabalho-foco`, `trabalho-operacional`, `reuniao`, `estudo`, `recados`, `casa`, `saude`, `financeiro`, `pessoal`, `criativo`.

### `calibracao.json`

```json
{
  "categorias": { "trabalho-foco": { "n": 12, "fator": 1.35, "atualizado_em": "2026-08-01" } },
  "registros": [ { "tarefa_id": "t-...", "categoria": "trabalho-foco", "estimado": 60, "real": 95, "data": "2026-08-01" } ]
}
```

`fator` = média de `real/estimado` na categoria. **Aplicar com amortecimento** para não superajustar com poucos dados:
`fator_aplicado = 1 + (fator - 1) × min(n / 5, 1)`, limitado a `[0.7, 2.0]`.

## Fluxos

### Fluxo 1 — Capturar (padrão quando o usuário manda uma tarefa solta)

1. **Uma mensagem pode conter várias tarefas.** Áudio transcrito vem em fluxo corrido ("preciso ligar pro contador, comprar ração e terminar aquele relatório até quarta") — separar em itens distintos, nunca tratar como uma tarefa só.
2. Para cada item, extrair: título curto e acionável, categoria, prazo (interpretar "até quarta", "amanhã cedo", "essa semana"), hora fixa se houver, contexto, e se é divisível.
3. **Estimar duração** nesta ordem:
   - Duração dita pelo usuário → `informada`, confiança alta.
   - Tarefa parecida no `historico/` → usar o tempo real dela → `calibrada`.
   - Senão, estimativa base pela categoria × `fator_aplicado` da calibração → `estimada`.
   - Bases de referência: recado/ligação 15 min · e-mail ou mensagem elaborada 20 min · reunião 60 min · tarefa de foco 90 min · estudo 50 min · saída de casa (ida+volta) 60 min mínimo.
4. **Perguntar duração só quando a incerteza for real** — ou seja, quando a tarefa não cai em nenhuma categoria conhecida ou a faixa plausível varia mais que 2×. Caso contrário, mostrar a estimativa e deixar o usuário corrigir com uma palavra. Nunca fazer mais de uma rodada de perguntas na captura.
   - Verbo vago (*"dar uma olhada"*, *"adiantar"*, *"ver aquilo"*) é justamente o caso de incerteza real: a mesma frase pode valer 15 min ou 3h. Perguntar oferecendo **níveis de profundidade concretos**, não pedindo um número.
5. Marcar `energia`: `alta` = exige raciocínio novo, escrita, decisão difícil; `media` = execução conhecida; `baixa` = mecânico, pode fazer cansado.
6. **Definir o critério de saída** de toda tarefa de duração ambígua — o que precisa existir para ela estar pronta ("sair com uma decisão", "esqueleto montado", "PDF salvo"). Vai no `detalhe` do bloco. É o que impede a tarefa de virar buraco negro.
7. Gravar no `backlog.json` com `status: "pendente"`.
8. Fechar com a alocação proposta em **uma linha**, não com um relatório:
   > *"Anotei 3: relatório (90min, foco, prazo qua), contador (15min, ligação), ração (20min, rua). Encaixei o relatório 9h–10h30 e juntei contador+ração num bloco de recados às 14h. Confirma?"*
   Se o dia de hoje já estiver publicado e a tarefa não for urgente, apenas confirmar o registro no backlog e dizer para quando ela está prevista.

### Fluxo 2 — Montar o dia ("planeja meu dia", "organiza minha semana")

1. Ler `perfil.md` (janelas fixas e picos de energia) e o `backlog.json`.
   - **Se o dia alvo for sábado ou domingo e o perfil não cobrir fim de semana, perguntar as janelas antes de alocar.** Não assumir que o padrão de dia útil vale.
2. Ler os compromissos reais do dia no Google Calendar (`list_events`). Se o conector não estiver conectado, avisar uma vez e seguir só com o `perfil.md`.
3. **Calcular as janelas livres** entre os blocos fixos.
4. **Reservar buffer: usar no máximo 80% de cada janela livre.** O dia real tem interrupções; agendar 100% garante que o plano quebre antes do almoço. As pausas contam como parte do buffer.
5. **Ordenar as tarefas** por:
   1. Hora fixa (compromissos, aulas, consultas) — entram primeiro, imutáveis.
   2. Prazo hoje ou amanhã.
   3. `prioridade: "mit"` — no máximo **3 MITs por dia**, e pelo menos 1 sempre alocada na primeira janela de energia alta.
   4. Prazo futuro, por *backward scheduling*: dividir a tarefa pelos dias úteis até o prazo e alocar a fatia de hoje. Uma tarefa de 6h com prazo em 3 dias vira 2h hoje, não "6h no último dia".
   5. Resto, por ordem de chegada.
6. **Casar energia com janela.** Tarefa `energia: alta` só entra em janela marcada como pico no `perfil.md`. Nunca alocar foco profundo na janela pós-almoço, a não ser que o perfil diga o contrário.
   - Exceção: se a janela de pico sobra depois de acomodar as tarefas de energia alta, **preencher o resto dela com as de energia média do mesmo contexto** em vez de espalhá-las pelo dia. Concentrar é melhor que fragmentar, e libera o resto do dia inteiro.
7. **Agrupar por contexto** para reduzir custo de troca: todas as ligações num bloco, todos os recados de rua num bloco, tudo de computador junto.
8. **Varredura:** tarefas de menos de 10 min não viram bloco próprio — juntar num bloco `varredura` de 30 min (tipicamente fim da manhã ou fim do dia).
9. **Fatiar** tarefas com mais de 90 min e `divisivel: true` em sessões de 50–90 min, com 10 min de pausa entre elas. Nomear as fatias ("parte 1 — levantar dados").
10. **Pausas:** 10 min depois de bloco de foco, 5 min depois de bloco leve. Respeitar refeições do perfil como blocos fixos.
11. **O que não couber vai para `nao_couberam`.** Não empurrar em silêncio. Apresentar assim e esperar decisão:
    > *"Sobraram 2h05 de tarefa e 0 min de janela. Ficaram de fora: revisar contrato (60min) e organizar planilha (65min). Corto, empurro pra amanhã, ou você quer tirar algo do que já está no plano?"*
12. Gerar `agenda-hoje.json` + `agenda-hoje.md`, marcar as tarefas como `agendada` no backlog.
13. **Mostrar o plano como timeline compacta**, seguida de uma linha explicando a lógica da alocação (por que aquela tarefa foi para aquela janela) — não um relatório:
    ```
    08:00 ─ 09:00  Academia                  [fixo]
    09:00 ─ 10:30  Relatório X — parte 1     [foco · MIT]
    10:30 ─ 10:40  Pausa
    10:40 ─ 11:10  Varredura (3 pendências)
    ...
    Alocado: 2h00   ·   Fora do plano: nada
    ```

### Fluxo 3 — Publicar (Calendar + notificações)

1. Escrever `agenda-hoje.json`. O notificador do Windows pega automaticamente em até 20s — **não é preciso reiniciar nada**.
2. Verificar o heartbeat: `.notificador/notificador.alive` com menos de 60s. Se estiver velho ou ausente, pedir ao usuário para dar dois cliques em `Instalar-Notificador.bat` (só precisa uma vez na vida — depois sobe sozinho no logon).
3. **Google Calendar** — o conector **não tem ferramenta de criar calendário**. Resolver com `list_calendars` e:
   - Se existir um calendário chamado "Agenda do Dia", usar esse `calendarId`.
   - Senão, usar o primário (`calendarId: "primary"`, que a API entende como o calendário principal da conta) e distinguir por cor. Guardar o id usado em `calendario_id` no `agenda-hoje.json`.
   - Se o usuário reclamar de poluição no calendário, orientar a criar manualmente um calendário "Agenda do Dia" no app (Configurações → Adicionar calendário) — depois disso a skill passa a usá-lo sozinha.
4. Criar **um evento por bloco de tipo `tarefa`, `varredura` ou `fixo`**. Nunca criar evento para `pausa` ou `buffer`.
   - `colorId: "9"` para tarefas/varredura, `"8"` para blocos fixos e protegidos.
   - `overrideReminders: [{"method":"popup","minutes":10}]` nas tarefas — **é esse lembrete que aciona a notificação no celular**. `[]` nos blocos fixos, para não incomodar.
   - `timeZone`: o fuso do `perfil.md` (campo `fuso`; se faltar, use o da sessão e grave no perfil), com os horários em ISO e o offset desse fuso na data do evento (ex.: `America/Sao_Paulo` → `-03:00`).
   - **Não usar `eventType: "FOCUS_TIME"`** — o conector rejeita com "invalid argument". Deixar o padrão `DEFAULT`.
   - Colocar o critério de saída da tarefa no `description`, junto com a marca `Agenda do Dia · bloco <id>`.
5. Guardar o `gcal_event_id` em cada bloco. Ao replanejar, usar `update_event`/`delete_event` com esses IDs — **nunca criar duplicata**. Antes de publicar, se o bloco já tiver `gcal_event_id`, é update, não create.
6. Confirmar em uma linha o que foi publicado e quando cai o primeiro lembrete.

### Fluxo 4 — Durante o dia

Gatilhos e respostas:

| O usuário diz | Ação |
|---|---|
| "o que eu faço agora?" | Ler `agenda-hoje.json`, comparar com a hora atual, responder **só o bloco atual** e o próximo. Sem relatório. |
| "terminei X" / "feito" | Marcar `status: "feita"`, registrar o tempo real (hora atual − início do bloco) na calibração. Se sobrou tempo, oferecer puxar a próxima tarefa. |
| "atrasei" / "ainda tô no X" | Perguntar quanto falta. Recalcular **só do agora até o fim do dia** — nunca remexer no que já passou. Republicar. |
| "surgiu algo urgente" | Capturar, alocar imediatamente, e mostrar o que foi deslocado por isso. Sempre dizer o custo: *"entra às 14h, mas isso empurra o relatório pra amanhã"*. |
| "pula esse" / "não vou fazer" | `adiada` ou `cancelada`; perguntar qual das duas se não estiver claro. |

Regra: intervenções durante o dia devem ser **curtas**. O usuário está no meio de alguma coisa.

### Fluxo 5 — Fechar o dia (retrospectiva)

1. Listar os blocos e perguntar de uma vez só o que foi feito, o que não foi, e onde estourou o tempo.
2. Para cada tarefa concluída com tempo real conhecido, gravar um registro em `calibracao.json` e recalcular o `fator` da categoria.
3. Migrar não feitas para o backlog com `status: "pendente"`; se uma tarefa foi adiada 3 vezes, **apontar isso e perguntar se ela deve simplesmente morrer** — tarefa que não é feita há 3 dias geralmente não é uma tarefa, é uma decisão pendente.
4. Salvar `historico/AAAA-MM-DD.json` com blocos planejados vs. realizados.
5. Fechar com uma métrica curta e sem julgamento moral:
   > *"Feitas 5 de 7. Aderência ao plano: 71%. Tarefas de foco estão levando 1,4× o estimado — já ajustei as próximas estimativas."*
6. Oferecer montar o dia seguinte agora (é o melhor momento — o contexto está fresco).

### Fluxo 6 — Onboarding (primeira execução, ou se `perfil.md` não existir)

Entrevistar em **uma rodada só**, depois escrever `perfil.md`:

- Horário de acordar e dormir.
- Blocos fixos recorrentes por dia da semana (trabalho, aulas, academia, refeições, deslocamentos).
- Em que horário se sente mais afiado, e em que horário rende pouco.
- Duração de foco confortável antes de precisar de pausa.
- **Como é o fim de semana** — é a lacuna mais comum e a que mais gera pergunta repetida depois.

Não pergunte o fuso: use o da sessão e grave no `perfil.md` como `fuso: <IANA>` (ex.: `fuso: America/Sao_Paulo`).

O `perfil.md` deve conter, além das janelas e do fuso: uma tabela de blocos fixos, uma linha de **capacidade real** (soma das janelas livres × 0,8) e uma seção **"A confirmar"** listando tudo que foi assumido em vez de informado.

Depois do onboarding, propor a instalação do notificador e a conexão do Google Calendar.

## Automação recorrente

Depois do primeiro dia bem montado, oferecer (via `mcp__scheduled-tasks__create_scheduled_task`):

- **Planejamento matinal** — dias úteis às 7h30: ler o backlog, montar o dia, publicar e notificar.
- **Fechamento** — dias úteis às 20h: retrospectiva e migração de pendências.

Não criar sem perguntar.

## Notificações — como funcionam

**Windows (desktop):** `notificador.ps1` roda em background desde o logon, lê `agenda-hoje.json` a cada 20s e dispara toast nativo (WinRT; cai para balloon tip se indisponível) X minutos antes do bloco e na hora do início. Instalação é uma vez só, via `Instalar-Notificador.bat` (registra uma tarefa `AgendaDoDia` no Agendador de Tarefas do Windows, `ONLOGON`, sem janela).

**Celular:** vem do app do Google Calendar, pelo `overrideReminders` de 10 min configurado em cada evento. Não requer nada instalado além do app já logado na mesma conta.

Diagnóstico: `Testar-Notificacao.bat` dispara um toast de teste e mostra se o heartbeat existe. Se o toast não aparece, a causa mais comum é o **Assistente de Foco / Não Perturbe** do Windows.

Desinstalar: `schtasks /Delete /TN "AgendaDoDia" /F`.

Se algum arquivo do `.notificador/` sumir, recriar. O essencial do loop: PowerShell puro (sem módulos externos), código em **ASCII apenas** (o `.ps1` é lido sem BOM pelo PowerShell 5.1 e acentos quebram — todo texto acentuado vem do JSON lido com `-Encoding UTF8`), toast via `[Windows.UI.Notifications.ToastNotificationManager]` usando o AppId `{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\WindowsPowerShell\v1.0\powershell.exe`, mutex `Local\AgendaDoDiaNotificador` para instância única, e `disparados.json` guardando as chaves `data|bloco_id|tipo` já notificadas.

## Regras de conduta

- **Não vire um app de produtividade falante.** Respostas curtas. O valor está no plano, não na explicação do plano.
- **Nunca invente que uma tarefa cabe.** Se a soma passa da janela, dizer isso com os números.
- **Sempre mostre o custo de uma inserção urgente** — o que sai do dia para aquilo entrar.
- **Salvar o estado a cada operação**, nunca só no fim da conversa.
- **Idempotência:** replanejar o mesmo dia duas vezes não pode duplicar eventos no Calendar nem tarefas no backlog.
- **Não moralizar.** Dia improdutivo é dado de calibração, não falha de caráter. Sem coaching não solicitado.
- Ao interpretar áudio transcrito, tolerar erro de transcrição: se um nome ou número parecer estranho, confirmar aquele item específico em vez de assumir.

