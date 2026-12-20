---
name: "questoes-favoritas-tec"
description: "Captura as questões favoritas (as de dificuldade) do Tec Concursos no navegador do usuário, cruza com relatórios de testes anteriores guardados no Google Drive e gera questões parecidas em HTML (com relatório) ou PDF. Para quem não usa o Tec, gera questões só pelo assunto, usando os relatórios anteriores. Também guarda no Drive, numa pasta por matéria, os relatórios que o usuário anexar e as provas geradas."
---

# Questões parecidas com as favoritas do Tec Concursos

As questões favoritadas no Tec Concursos são as que o usuário tem **dificuldade**. Esta skill lê essas questões direto do site (https://www.tecconcursos.com.br/questoes/favoritas), nos grupos que ele escolher, e gera questões **inéditas e parecidas** que treinam o mesmo ponto fraco.

O HTML gerado tem um botão **"Chutei"** em cada questão e, ao finalizar a prova, um botão **"Baixar relatório (.json)"**. O usuário anexa o relatório no chat e a skill o guarda no **Google Drive**, numa pasta por matéria. Na próxima execução, a skill **busca sozinha** esses relatórios no Drive e **mistura as favoritas do site com o histórico de desempenho**, para dar mais peso às favoritas em que ele continua errando e menos peso às que já domina.

### Pasta no Google Drive

```
Meu Drive/{drive.raiz}/
├── estudos-config.json                  (configuração do usuário)
├── revisao-espacada/revisoes.csv        (da skill revisao-espacada)
├── testes/                              (relatórios .json, Passo 10)
│   ├── Matemática/
│   │   └── 2026-12-05 - Matemática - Porcentagem - Cesgranrio.json
│   └── Português/
│       └── ...
├── provas/                              (provas geradas, Passo 9)
│   └── Matemática/
│       └── 2026-12-05 - Matemática - Porcentagem - Cesgranrio.prova.json
└── resolucoes/                          (PDFs da skill resolucao-dos-erros)
```

- Nome do relatório: `AAAA-MM-DD - <Matéria> - <Assunto> - <Banca>.json`. A data e a matéria permitem localizar e filtrar sem abrir os arquivos. Se o assunto não existir (modo por grupos com vários assuntos), use o nome do grupo. Se o nome já existir na pasta, acrescente ` - 2`, ` - 3`.
- Nome da prova: o mesmo do HTML, com `.prova.json` no fim. As provas ficam numa pasta separada (`provas/`) para não se misturarem com os relatórios no Passo 1.
- Use o conector do Google Drive (`mcp__Google_Drive__*`, carregue com ToolSearch). Para achar uma pasta: `search_files` com `title = '<nome>' and mimeType = 'application/vnd.google-apps.folder' and parentId = '<id_pai>'` (`'root'` para o Meu Drive). Pasta que não existir, crie com `create_file` (`contentMimeType: "application/vnd.google-apps.folder"`). Guarde os IDs durante a conversa.
- Se o conector do Drive não estiver na sessão, avise uma vez, sugira conectá-lo (SearchMcpRegistry → SuggestConnectors) e use o caminho antigo: pedir os relatórios anexados.

### Modos de uso

| Modo | Quando | O que muda |
|---|---|---|
| **Por grupos** (padrão) | o usuário chama a skill direto | ele escolhe os grupos de favoritas (Passo 3) |
| **Por assunto** | chamada pela skill `revisao-do-dia`, ou o usuário pede "questões de <assunto>" | recebe a lista `{materia, assunto, caderno_url}`, a banca e a quantidade já escolhidas; veja "Modo por assunto" abaixo |
| **Por assunto, sem Tec** | o mesmo, com `plataforma: null` na configuração | não abre navegador; gera pelo assunto e pelos relatórios anteriores |
| **Subir relatório** | o usuário anexa um ou mais relatórios `.json` (ou diz "salva meu relatório") | vai direto ao Passo 10 |

A geração e a renderização reaproveitam a skill **questoes-concurso**: mesmo formato `prova.json`, mesmo `references/bancas.md` e mesmos scripts. O que muda é a **origem** das questões (as favoritas do Tec) e a camada de relatório.

---

## Passo 0 — Preparar

0. **Configuração.** Se outra skill (ex.: `revisao-do-dia`) já passou a configuração, use essa. Senão, leia `references/configuracao.md` e carregue o `estudos-config.json` como ele manda; se não existir, faça a configuração inicial descrita lá. Neste arquivo, `{campo}` é um valor dessa configuração (ex.: `{drive.raiz}`, `{fuso}`). Sem `plataforma` (`null`), o modo **por grupos** não existe: se o usuário pedir "questões das minhas favoritas", diga em uma linha que isso exige o Tec configurado ("configurar meus estudos") e ofereça gerar pelo assunto.
1. Carregue a skill `questoes-concurso` com a ferramenta Skill. Anote a pasta dela (`QC_DIR`, onde está o SKILL.md dela), porque os scripts e o `references/bancas.md` estão lá. Siga as regras de qualidade dela (o Passo 4 de lá) ao escrever as questões.
2. Crie os scripts desta skill no diretório de trabalho: copie **exatamente** os dois blocos da seção "Scripts" no fim deste arquivo para `scripts_tec/injetar_relatorio.py` e `scripts_tec/consolidar_relatorios.py` (com a ferramenta Write).
3. **Navegador** (só com `plataforma`): use o de `{navegador.preferido}`, como explica a seção "Navegador" de `configuracao.md` (skill do navegador carregada antes do primeiro passo, ferramentas numa única ToolSearch, abas novas, o que fazer se ele não responder). Se a `revisao-do-dia` já abriu abas, reaproveite o mesmo navegador.
4. Crie uma lista de tarefas (TaskCreate): relatórios do Drive → login → grupos → captura → prioridades → banca e quantidade → gerar → validar → entregar e guardar a prova → subir relatório.

## Passo 1 — Buscar no Drive os relatórios de testes anteriores

Não pergunte ao usuário se ele tem relatórios: procure no Drive. Faça isto **em paralelo** com o login e a captura, porque uma coisa não depende da outra.

1. Ache `{drive.raiz}` → `testes` (veja "Pasta no Google Drive"). Se não existir, é a primeira vez: siga sem histórico e avise em uma linha.
2. Escolha as pastas de matéria:
   - **modo por assunto**: as pastas das matérias recebidas;
   - **modo por grupos**: todas as subpastas de `testes` (`search_files` com `parentId = '<id_testes>'`); depois da captura, use só as das disciplinas das favoritas escolhidas.
3. Liste os `.json` de cada pasta (`parentId = '<id_materia>'`, `orderBy: "modifiedTime desc"`). Para não pesar, use os relatórios dos **últimos 120 dias** (no máximo 30 por matéria); os mais antigos quase não pesam no score (meia-vida de 30 dias). No modo por assunto, dê preferência aos arquivos com o assunto no nome, mas inclua também os outros da matéria, porque a mesma favorita pode ter aparecido num teste de outro assunto.
4. Baixe cada um com `download_file_content` (vem em base64), decodifique e salve em `relatorios/` no diretório de trabalho.

Se a pasta não tiver nada ou o Drive não estiver disponível e o usuário tiver relatórios no computador, aceite também anexos ou uma pasta conectada (device_list_dir + device_stage_files).

Com os arquivos em mãos, rode:

```bash
python3 scripts_tec/consolidar_relatorios.py relatorios/*.json -o prioridades.json
```

O script ignora arquivos que não são relatórios desta skill e também relatórios duplicados. Ele calcula um **score** e uma **faixa** para cada favorita que já apareceu em testes:

- `critica`: continua errando, deixando em branco ou acertando no chute;
- `atencao`: melhorando, mas ainda com falhas;
- `neutra`: sem sinal forte;
- `dominada`: acertou com segurança nos 2 últimos testes, ou o score caiu a zero.

Ele também gera o desempenho por assunto, com os `pontos_treinados` em que ele falhou em cada assunto (é a base do modo sem Tec). Nas favoritas, os campos `pontos_treinados` e `riscou_a_correta` mostram **onde** ele erra; use isso para escolher o ângulo das questões novas.

## Passo 2 — Abrir os favoritos e checar o login

**Sem `plataforma`: pule este passo.**

Abra `https://www.tecconcursos.com.br/questoes/favoritas` e leia a página como texto (`get_page_text` / `read_page`).

**Se a página redirecionar para `/login`** (ou pedir "logue ou cadastre-se"), o usuário precisa entrar na conta dele. **Nunca digite e-mail, senha nem código por ele.** Oriente assim:

> Preciso que você faça login no Tec Concursos na aba que eu abri. Entre com seu e-mail e senha ou com login social e me avise com um "pronto".

Quando ele avisar, recarregue a página de favoritas e confirme que o login deu certo. No Chrome, o login costuma já estar ativo. No navegador embutido, o login cai quando ele usa o Tec em outro navegador: se for o caso, diga isso em uma linha ao pedir o login. Se aparecer CAPTCHA ou outra verificação, peça que ele resolva; não tente resolver.

## Modo por assunto

Usado pela skill `revisao-do-dia` (ou quando o usuário pede questões de assuntos específicos). Entradas: lista de `{materia, assunto, caderno_url}`, banca e quantidade por assunto. Se a banca e a quantidade vierem prontas, **não pergunte de novo** (pule o Passo 6); se faltarem, pergunte só o que falta.

1. **Favoritas do assunto.** Em vez de perguntar os grupos (Passo 3), percorra os grupos de favoritas e fique só com as questões cuja disciplina/assunto casa com cada `{materia, assunto}` (compare sem acento e sem maiúsculas; aceite assunto que contém o outro, ex.: "Porcentagem" casa com "Porcentagem e juros"). Comece pelos grupos cujo nome lembra a matéria. Leia os metadados na listagem e só abra os detalhes das questões que casam, para gastar menos navegação.
2. **Complemento pelo caderno.** Se um assunto tiver menos de 3 favoritas, complete a base com questões do caderno dele (`caderno_url`, já aberto pela `revisao-do-dia`): leia as primeiras questões até ter cerca de 5 bases, com as mesmas regras da captura (Passo 4: só ler, não responder). Registre-as com `grupo: "caderno: <nome do caderno>"`; o `id_tec` segue igual, então elas entram no histórico como as favoritas.
3. Sem favoritas **e** sem caderno: avise e gere a partir do assunto e de conhecimento confiável (com WebSearch para legislação), marcando `origem_tec: null`.

**Sem `plataforma`** (não usa o Tec): pule os itens 1 a 3, sem abrir navegador e sem aviso. Para cada assunto:
- a base é o assunto, o histórico dos relatórios (item 4) e conhecimento confiável (WebSearch para legislação, jurisprudência e dados que mudam);
- se `prioridades.json` tiver o assunto, foque nos `pontos_treinados` dele (os pontos em que ele errou, deixou em branco ou chutou) e use ângulos novos para cada um; sem histórico, cubra os pontos que mais caem no assunto, na banca escolhida;
- em cada questão, `origem_tec: null` e `grupo_tec: null`; `ponto_treinado` e `assunto` continuam obrigatórios, porque o relatório e a próxima rodada dependem deles;
- no `prova.json`, `fonte`: "Gerada pelo assunto".
4. Busque os relatórios só das matérias recebidas (Passo 1) e priorize como no Passo 5, **separadamente para cada assunto**.
5. Gere **um `prova.json` e um HTML por assunto** (Passos 7 e 8), com `materia` e `assunto_revisao` preenchidos. Envie cada HTML assim que ficar pronto, sem esperar os outros.

## Passo 3 — Listar os grupos de favoritas e perguntar quais usar

Identifique **todos os grupos** de favoritas, com o nome e, se aparecer, a quantidade de questões de cada um. Use `read_page`/`find`. Se a lista vier por requisição de rede, `read_network_requests` (filtrando por `favorit`) costuma mostrar o JSON com nomes e contagens, que é mais confiável que a tela. Tire um screenshot se a estrutura não estiver clara.

Pergunte com `AskUserQuestion`, **`multiSelect: true`**:
- "Quais grupos de favoritas devo usar como base?" — uma opção por grupo, com a quantidade no `description` (ex.: "23 questões"). Se houver relatórios, acrescente ao `description` quantas favoritas do grupo estão nas faixas crítica ou atenção (ex.: "23 questões · 5 críticas").
- Cada pergunta aceita no máximo 4 opções. Com mais de 4 grupos, divida em várias perguntas multiSelect na mesma chamada (até 4 perguntas de 4 grupos cada). Com mais de 16 grupos, liste todos numerados numa mensagem (SendUserMessage) e peça que ele responda com os números.
- Se houver só um grupo, não pergunte: use esse grupo e avise em uma linha.

## Passo 4 — Capturar e VISUALIZAR as questões

Abra cada grupo escolhido e percorra **todas as páginas** (paginação, "carregar mais", rolagem). Registre cada questão em `favoritas.json`:

```json
{
  "grupo": "Nome do grupo",
  "id_tec": "Q1234567",
  "banca": "CEBRASPE", "orgao": "", "cargo": "", "ano": "",
  "disciplina": "", "assunto": "",
  "tipo": "certo_errado | multipla_escolha",
  "texto_base": "",
  "enunciado": "",
  "alternativas": [{"letra": "A", "texto": ""}],
  "gabarito": "C",
  "gabarito_fonte": "site | deduzido",
  "tem_imagem": false,
  "observacoes": "tabelas, gráficos e fórmulas descritos aqui"
}
```

Use **sempre o mesmo formato de ID** (o código da questão que o Tec mostra, ex.: `Q1234567`), porque é ele que liga a favorita aos relatórios.

- **Texto primeiro:** `get_page_text`/`read_page`. Se a página carregar as questões por API, o JSON em `read_network_requests` traz enunciado, alternativas e metadados completos; prefira-o. Só leia: não chame nada que altere dados.
- **Visualize sempre.** Tire screenshot (e use `zoom` quando precisar) de cada questão para ver o que o texto não mostra: imagens, gráficos, tabelas, fórmulas, trechos destacados e texto associado. Descreva esse conteúdo em `observacoes`, porque ele também é base para a questão nova. Se o ponto central de uma questão for uma imagem que você não consegue interpretar, marque a questão e avise o usuário no final.
- **Gabarito:** use o que o site mostra sem resolver a questão (gabarito exibido, "ver resposta", comentário). **Não responda questões na conta do usuário**: isso mexe nas estatísticas dele e pode gastar a cota diária do plano. Se o gabarito não estiver visível, resolva você mesmo, marque `gabarito_fonte: "deduzido"` e, em lei ou norma, confirme o texto vigente com WebSearch.
- **Não altere os favoritos** (não desfavorite, não mova nem renomeie grupos).
- Navegue página a página, sem disparar muitas requisições em paralelo. Em grupos muito grandes (100 ou mais questões), pergunte se ele quer usar todas ou uma amostra. **Com relatórios**, a amostra prioriza as favoritas críticas e de atenção.
- Se aparecer um limite do plano (ex.: cota diária de questões), pare, informe quantas questões foram capturadas e pergunte se ele quer seguir só com elas.

## Passo 5 — Montar a lista priorizada (favoritas + relatórios)

Cruze `favoritas.json` com `prioridades.json` pelo `id_tec` / `origem_tec`:

| Situação da favorita | Questões novas (modo "por favorita") |
|---|---|
| `critica` | o dobro do padrão, cada uma com um ângulo diferente |
| `atencao` | padrão + 1 |
| sem histórico (nova) ou `neutra` | o padrão |
| `dominada` | 1 de manutenção, só se houver espaço; senão nenhuma |

- No modo **total fixo**, distribua o total proporcionalmente ao score. Favoritas sem histórico contam com score 1, e cada favorita sem histórico recebe pelo menos 1 questão, para todas entrarem no rodízio.
- Favoritas que aparecem nos relatórios mas não estão mais nos grupos escolhidos (desfavoritadas ou de outro grupo) ficam de fora.
- Se um **assunto** tem desempenho ruim nos relatórios mas poucas favoritas, dê mais peso às favoritas desse assunto.
- Sem relatórios, todas as favoritas recebem o padrão.

Mostre ao usuário um resumo curto antes de gerar (ex.: "8 críticas, 5 em atenção, 12 novas, 3 dominadas → 41 questões").

## Passo 6 — Perguntar banca, formato e quantidade

Faça uma única chamada de `AskUserQuestion` e pule o que o usuário já respondeu no pedido. **A pergunta da banca é obrigatória**: sempre faça, mesmo que todas as favoritas sejam da mesma banca. Só pule se o usuário já tiver dito a banca no próprio pedido.

1. **Formato:** "Prefere receber as questões em HTML ou PDF?" Opções: `HTML interativo (com relatório de desempenho)`, `PDF (para imprimir)`, `Ambos (Recomendado)`. No `description` da opção PDF, avise que **o relatório só é gerado pelo HTML**: quem resolve no papel não alimenta a próxima rodada.
2. **Quantidade:** "Quantas questões novas por favorita (antes do ajuste pelos relatórios)?" Opções: `1 por favorita`, `2 por favorita`, `3 por favorita`, `Total fixo (ex.: 20)`. Se o total passar de ~60, sugira dividir em mais de um simulado.
3. **Banca (modelo de prova):** "Em qual modelo de prova (banca) as questões devem ser geradas?" Use as mesmas opções da `questoes-concurso`: `CEBRASPE (Certo/Errado)`, `FGV`, `FCC`, `Cesgranrio`. O usuário digita as demais em "Outro" (Vunesp, IBFC, Quadrix, AOCP, IDECAN, Consulplan, Fundatec…).
   - Coloque em primeiro lugar, com "(Recomendado)", a banca que predomina nas favoritas escolhidas ou, se não houver uma predominante, `{concurso.banca}` (no `description`, "banca de {concurso.nome}").
   - Se as favoritas misturarem bancas, troque uma das opções por `Manter a banca de cada favorita`. Nesse modo, cada questão nova segue a banca da sua favorita de origem.
   - Mostre no `description` de cada opção o formato que ela gera (ex.: "Certo/Errado, erro anula acerto", "5 alternativas A–E").

## Passo 7 — Gerar as questões parecidas

Antes de escrever, identifique para cada favorita **por que ela é difícil**: qual conceito, exceção, prazo, pegadinha de redação, cálculo ou interpretação ela cobra. Se houver relatórios, use também `pontos_treinados` (onde ele errou nas derivadas) e `riscou_a_correta` (sinal de confusão de conceito; nesse caso, contraste os dois conceitos vizinhos). A questão nova tem que exercitar **esse mesmo ponto**, não só o mesmo assunto.

"Parecida" significa:
- mesma disciplina, assunto e dificuldade (ou um pouco mais difícil);
- **no modelo da banca escolhida no Passo 6**, e não necessariamente no da favorita. Leia a seção dessa banca em `QC_DIR/references/bancas.md`. Para banca não listada, siga o perfil "Banca não listada" e confirme com WebSearch o número de alternativas e o estilo. A banca define o tipo de item, o número de alternativas, a `pontuacao`, a extensão do enunciado e as pegadinhas típicas.
- Quando o formato da favorita for diferente do da banca escolhida, **converta mantendo o ponto treinado**:
  - De Certo/Errado para múltipla escolha: o item julgado vira a alternativa correta ou um distrator, e as outras alternativas exploram erros vizinhos do mesmo ponto.
  - De múltipla escolha para Certo/Errado: gere itens que testam, cada um, a regra correta ou um dos distratores da original.
- **situação diferente**: outros personagens, números, dados ou artigos vizinhos, ou a mesma pegadinha aplicada por outro ângulo. Para uma favorita crítica que já foi testada antes, use um ângulo **que ainda não apareceu** nos `pontos_treinados` dela;
- **nunca** copiar nem só parafrasear a original.

Siga as regras de qualidade da `questoes-concurso`: distratores plausíveis, uma única correta, gabarito bem distribuído, resolução comentada no estilo de professor e `comentarios_alternativas`. Comece cada resolução com uma linha **"Ponto treinado:"** e, quando houver questão de origem, cite-a ("Inspirada na questão Q1234567 do Tec").

**Campos obrigatórios desta skill em cada questão do `prova.json`.** O relatório depende deles, e os scripts da `questoes-concurso` mantêm campos extras (sem Tec, `origem_tec` e `grupo_tec` vão como `null`):

```json
"origem_tec": "Q1234567",
"grupo_tec": "Nome do grupo",
"ponto_treinado": "frase curta com o ponto exercitado",
"assunto": "assunto como está no Tec"
```

Como não há material do usuário, a base é a questão original, o gabarito e conhecimento confiável. Em legislação, jurisprudência ou dados que mudam, confirme com WebSearch. Se a favorita estiver desatualizada, gere a questão nova pela regra vigente e avise no comentário.

Monte o `prova.json` no formato da `questoes-concurso`, com `banca` igual à banca escolhida, e `tipo` e `pontuacao` vindos dela (CEBRASPE: `certo_errado` com `{"acerto": 1, "erro": -1, "branco": 0}`; demais bancas: conforme `bancas.md`, ou o critério do edital se o usuário informar). Use `fonte`: "Tec Concursos — favoritas: <grupos>". Acrescente no topo do `prova.json` dois campos que vão para o relatório e definem onde ele será guardado no Drive: `"materia"` (a disciplina, ex.: "Matemática") e `"assunto_revisao"` (o assunto, ex.: "Porcentagem"). No modo por grupos, use a disciplina predominante e o nome do grupo (ou o assunto, se todas forem do mesmo). Só no modo `Manter a banca de cada favorita` pode haver bancas e tipos misturados. Nesse caso, gere **um arquivo por banca/tipo** (ex.: `prova_cebraspe.json`, `prova_fgv.json`), cada um com a sua `pontuacao`. Para 30 questões ou mais, escreva em lotes de ~10.

## Passo 8 — Validar, renderizar e injetar o relatório

Nomeie os arquivos no mesmo padrão do relatório, para o usuário ligar a prova ao resultado: `AAAA-MM-DD - <Matéria> - <Assunto> - <Banca>.html` (sem `:` nem `/`).

```bash
python3 QC_DIR/scripts/validar_prova.py prova.json
# HTML + relatório e botão "Chutei"
python3 QC_DIR/scripts/gerar_html.py prova.json "<nome>.html"
python3 scripts_tec/injetar_relatorio.py "<nome>.html"
# PDF
pip install reportlab --break-system-packages -q 2>/dev/null
python3 QC_DIR/scripts/gerar_pdf.py prova.json "<nome>.pdf"
```

- Quando a base veio do Tec (favoritas ou caderno), confira se **toda** questão tem `origem_tec` (ex.: `python3 -c "import json;q=json.load(open('prova.json'))['questoes'];print([x['numero'] for x in q if not x.get('origem_tec')])"` deve imprimir `[]`). Sem Tec, confira em vez disso que toda questão tem `ponto_treinado` e `assunto`.
- Corrija os erros que o validador apontar e reequilibre o gabarito se ele avisar. Revise cada gabarito contra o ponto da favorita: um gabarito errado é o pior defeito.
- Abra algumas páginas do PDF como imagem para conferir. No HTML, se houver um navegador headless, faça um teste rápido: responder, finalizar e baixar o relatório.

O que o HTML ganha com o injetor:
- botão **🎲 Chutei** em cada questão (fica travado depois de finalizar; "Refazer prova" limpa);
- na tela de resultado, **Baixar relatório (.json)** e **Copiar relatório** (se o download for bloqueado, o JSON aparece numa caixa de texto para copiar);
- o relatório traz, por questão: `origem_tec`, assunto, ponto treinado, status (acerto/erro/branco), alternativa marcada, gabarito, alternativas riscadas, `riscou_a_correta` e `chutou`; e mais `materia`, `assunto_revisao`, resumo, totais por favorita e por assunto, tempo total e `id_prova`;
- o arquivo baixado já sai com o nome do padrão do Drive (`AAAA-MM-DD - Matéria - Assunto - Banca.json`).

## Passo 9 — Entregar

Envie os arquivos com `SendUserFile` (o HTML com `display: "render"`).

**Guarde a prova no Drive** logo depois de enviar, sem pedir confirmação. O relatório não traz o texto das questões; é a prova guardada que permite à skill `resolucao-dos-erros` montar depois o PDF de resolução, mesmo em outra conversa. Para cada `prova.json` (um por assunto no modo por assunto; um por banca no modo de bancas misturadas):
1. Garanta `{drive.raiz}/provas/<Matéria>/` (mesma regra de nome de pasta do Passo 10).
2. Suba com `create_file`: `title: "<nome do HTML sem .html>.prova.json"`, `parentId`, `textContent: <conteúdo do prova.json>`, `contentMimeType: "application/json"`, `disableConversionToGoogleType: true`. Se o nome já existir na pasta, acrescente ` - 2`.
3. Se o Drive falhar, siga e avise em uma linha que, para a resolução, ele vai precisar anexar o HTML do teste.

A mensagem final deve ser curta:
- quantas questões, em qual banca/modelo de prova, de quais grupos e quantas favoritas serviram de base (se for CEBRASPE, lembre que a página calcula a nota líquida);
- se houve relatórios: o que está melhorando, o que continua crítico e quais favoritas parecem dominadas (sugira desfavoritá-las no Tec, mas não faça isso por ele);
- o que ficou de fora (imagem ilegível, limite do plano, gabarito deduzido);
- o pedido: **"Quando terminar, clique em Baixar relatório e anexe o arquivo aqui no chat. Eu guardo no seu Google Drive, na pasta da matéria, e uso nos próximos testes."**

Não repita as questões no chat. Quando chamada pela `revisao-do-dia`, deixe esse pedido para o fechamento dela (ela pede os relatórios junto com os assuntos estudados).

## Passo 10 — Subir o relatório para o Drive

Quando o usuário anexar um ou mais relatórios (nesta conversa ou em outra), para cada arquivo:

1. Leia o JSON. Se `tipo_arquivo` não for `relatorio-desempenho-tec`, diga que não é um relatório desta skill e pule.
2. Descubra os campos do nome:
   - **data**: `data` (só `AAAA-MM-DD`, no fuso do usuário: `{fuso}`);
   - **matéria**: `materia`; em relatórios antigos (sem o campo), deduza do `fonte`/`prova`/assuntos das questões e, se não der, pergunte;
   - **assunto**: `assunto_revisao`; senão, o assunto que mais aparece em `por_assunto`;
   - **banca**: `banca`.
3. Garanta as pastas `{drive.raiz}/testes/<Matéria>/` (crie as que faltarem). Use o nome da matéria com acentos e maiúsculas (como no Tec, se ele usar); antes de criar, procure uma pasta de matéria com nome equivalente sem acento/maiúsculas para não duplicar.
4. Evite duplicata: se já existir na pasta um arquivo com o mesmo nome, baixe e compare `id_prova` + `data`; se for o mesmo relatório, não suba de novo.
5. Suba com `create_file`: `title: "<AAAA-MM-DD> - <Matéria> - <Assunto> - <Banca>.json"`, `parentId`, `textContent: <JSON>`, `contentMimeType: "application/json"`, `disableConversionToGoogleType: true`.
6. Confirme em uma linha por arquivo: nome e pasta, mais o resumo do teste (acertos, erros, em branco; nota líquida se for CEBRASPE). Se der, aponte em uma frase a favorita ou o assunto que mais pesou.
7. Se a skill **não** foi chamada pela `revisao-do-dia` (ela faz essa pergunta no fechamento dela), pergunte uma vez, em uma linha, se ele quer o PDF com a resolução do que errou, deixou em branco ou chutou. Se quiser, carregue a skill `resolucao-dos-erros` com os relatórios. Se nenhum relatório tiver erro, questão em branco ou chute, não pergunte.

Subir o relatório que o próprio usuário anexou para guardar é o objetivo da skill: faça sem pedir confirmação.

---

## Scripts

Copie cada bloco **exatamente** para o arquivo indicado (Passo 0).

### scripts_tec/injetar_relatorio.py

```python
#!/usr/bin/env python3
"""Acrescenta ao HTML gerado pela questoes-concurso:
- botão "Chutei" em cada questão;
- botões "Baixar relatório (.json)" e "Copiar relatório" na tela de resultado.

Uso: python3 injetar_relatorio.py prova.html   (altera o arquivo no lugar)
"""
import sys
from pathlib import Path

MARCA = "<!--tec-relatorio-v1-->"

BLOCO = MARCA + r"""
<style>
.chute{margin-left:auto;font-size:.82rem;border:1px solid #c9ced6;background:#fff;border-radius:999px;padding:3px 10px;cursor:pointer;color:#555}
.chute[aria-pressed="true"]{background:#fff4d6;border-color:#e0a800;color:#7a5600;font-weight:600}
.chute:disabled{cursor:default;opacity:.75}
.rel-box{margin-top:14px;padding:12px 14px;border:1px dashed #9aa4b2;border-radius:10px;font-size:.9rem}
.rel-box p{margin:0 0 8px}
.rel-box textarea{width:100%;height:140px;margin-top:8px;font:12px monospace;display:none}
@media print{.chute,.rel-box{display:none}}
</style>
<script>
(function(){
"use strict";
if(typeof PROVA==='undefined'||!PROVA||!PROVA.questoes) return;
const $=(s,el=document)=>el.querySelector(s), $$=(s,el=document)=>Array.from(el.querySelectorAll(s));
const CE = PROVA.tipo==='certo_errado';
function hash(s){let h=5381;for(let i=0;i<s.length;i++)h=((h<<5)+h+s.charCodeAt(i))|0;return (h>>>0).toString(36);}
const QS = PROVA.questoes.map((q,i)=>Object.assign({},q,{n:q.numero!=null?q.numero:i+1}));
const ID = hash(PROVA.titulo+'|'+QS.length+'|'+(QS[0]&&QS[0].enunciado||''));
const KEY = 'qc-chute-'+ID;
let CH = {};
try{ CH = JSON.parse(localStorage.getItem(KEY)||'{}')||{}; }catch(e){}
const saveCH=()=>{ try{ localStorage.setItem(KEY, JSON.stringify(CH)); }catch(e){} };
const finished=()=>!!$('#resultado.on');

// botão Chutei em cada questão
$$('.q').forEach(card=>{
  const n=card.dataset.n, foot=$('.q-foot',card); if(!foot) return;
  const b=document.createElement('button');
  b.type='button'; b.className='chute'; b.title='Marque se você chutou esta resposta';
  b.textContent='🎲 Chutei'; b.dataset.n=n;
  b.onclick=()=>{ if(finished()) return; CH[n]=!CH[n]; if(!CH[n]) delete CH[n]; saveCH(); paintCH(); };
  foot.appendChild(b);
});
function paintCH(){
  const fin=finished();
  $$('.chute').forEach(b=>{ b.setAttribute('aria-pressed', String(!!CH[b.dataset.n])); b.disabled=fin; });
}

// lê o resultado da própria página (não depende do localStorage)
function statusOf(card){
  if(card.classList.contains('is-ok')) return 'acerto';
  if(card.classList.contains('is-bad')) return 'erro';
  return 'branco';
}
function tempo(){
  const t=($('#timer')||{}).textContent||'0:00', p=t.split(':').map(Number);
  return p.reduce((a,x)=>a*60+(x||0),0);
}
function relatorio(){
  const qs = QS.map(q=>{
    const card=document.getElementById('q-'+q.n), st=statusOf(card);
    const gab=String(q.gabarito||'').trim().toUpperCase();
    let marcada=null;
    if(st==='acerto') marcada=gab;
    else if(st==='erro'){ const w=$('.alt.wrong',card); marcada=w?w.dataset.l:null; }
    const riscadas=$$('.alt.struck',card).map(li=>li.dataset.l);
    return {
      numero:q.n, origem_tec:q.origem_tec||null, grupo_tec:q.grupo_tec||null,
      assunto:q.assunto||'', ponto_treinado:q.ponto_treinado||'',
      status:st, marcada:marcada, gabarito:gab, riscadas:riscadas,
      riscou_a_correta: riscadas.includes(gab), chutou: !!CH[q.n]
    };
  });
  const r={acertos:0,erros:0,branco:0,acertos_no_chute:0};
  qs.forEach(q=>{ if(q.status==='acerto'){r.acertos++; if(q.chutou) r.acertos_no_chute++;} else if(q.status==='erro') r.erros++; else r.branco++; });
  const pf={}, pa={};
  qs.forEach(q=>{
    const add=(m,k)=>{ m[k]=m[k]||{questoes:0,acertos:0,erros:0,branco:0,acertos_no_chute:0}; const o=m[k]; o.questoes++;
      if(q.status==='acerto'){o.acertos++; if(q.chutou)o.acertos_no_chute++;} else if(q.status==='erro')o.erros++; else o.branco++; };
    if(q.origem_tec) add(pf,q.origem_tec);
    add(pa,q.assunto||'Geral');
  });
  return {
    tipo_arquivo:'relatorio-desempenho-tec', versao:2, id_prova:ID,
    prova:PROVA.titulo||'', banca:PROVA.banca||'', tipo:PROVA.tipo||'', fonte:PROVA.fonte||'',
    materia:PROVA.materia||'', assunto_revisao:PROVA.assunto_revisao||'',
    data:new Date().toISOString(), tempo_total_s:tempo(), total:qs.length,
    resumo:r, por_favorita:pf, por_assunto:pa, questoes:qs
  };
}
// Nome no padrão do Drive: "AAAA-MM-DD - Matéria - Assunto - Banca.json"
function limpa(s){ return String(s||'').replace(/[^\p{L}\p{N} ._-]+/gu,' ').replace(/\s+/g,' ').trim().slice(0,40); }
function nomeArq(){
  const d=new Date(), p=x=>String(x).padStart(2,'0');
  const data=`${d.getFullYear()}-${p(d.getMonth()+1)}-${p(d.getDate())}`;
  const partes=[data, limpa(PROVA.materia), limpa(PROVA.assunto_revisao||PROVA.titulo||'prova'), limpa(PROVA.banca)].filter(Boolean);
  return partes.join(' - ')+'.json';
}
function baixar(){
  const txt=JSON.stringify(relatorio(),null,2);
  try{
    const a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([txt],{type:'application/json'}));
    a.download=nomeArq(); document.body.appendChild(a); a.click();
    setTimeout(()=>{URL.revokeObjectURL(a.href); a.remove();},1000);
  }catch(e){ mostrar(txt); }
}
function mostrar(txt){ const ta=$('#rel-txt'); if(ta){ ta.style.display='block'; ta.value=txt; ta.select(); } }
async function copiar(){
  const txt=JSON.stringify(relatorio(),null,2), b=$('#rel-copy');
  try{ await navigator.clipboard.writeText(txt); b.textContent='✓ Copiado'; setTimeout(()=>b.textContent='Copiar relatório',2000); }
  catch(e){ mostrar(txt); b.textContent='Selecione e copie abaixo'; }
}
function addBox(){
  const box=$('#resultado'); if(!box||!box.classList.contains('on')||$('.rel-box',box)) return;
  const d=document.createElement('div'); d.className='rel-box';
  d.innerHTML='<p><b>Relatório de desempenho</b> — baixe e anexe no chat do Claude: ele guarda no seu Google Drive e usa nos próximos testes para focar no que você mais errou.</p>'+
    '<button class="btn primary" id="rel-dl" type="button">Baixar relatório (.json)</button> '+
    '<button class="btn" id="rel-copy" type="button">Copiar relatório</button>'+
    '<textarea id="rel-txt" readonly aria-label="Relatório em JSON"></textarea>';
  box.appendChild(d);
  $('#rel-dl').onclick=baixar; $('#rel-copy').onclick=copiar;
}
const res=$('#resultado');
if(res) new MutationObserver(()=>{ addBox(); paintCH(); }).observe(res,{childList:true,attributes:true,attributeFilter:['class']});
// "Refazer prova" também zera os chutes
document.addEventListener('click',e=>{
  if(e.target.closest&&e.target.closest('#btn-redo')) setTimeout(()=>{ if(!finished()){ CH={}; saveCH(); paintCH(); } },0);
},true);
addBox(); paintCH();
})();
</script>
"""


def main():
    if len(sys.argv) != 2:
        print(__doc__); sys.exit(2)
    p = Path(sys.argv[1])
    html = p.read_text(encoding="utf-8")
    if MARCA in html:
        print("Relatório já injetado."); return
    i = html.rfind("</body>")
    if i < 0:
        sys.exit("HTML sem </body>.")
    p.write_text(html[:i] + BLOCO + html[i:], encoding="utf-8")
    print(f"Relatório e botão 'Chutei' adicionados em {p}")


if __name__ == "__main__":
    main()
```

### scripts_tec/consolidar_relatorios.py

```python
#!/usr/bin/env python3
"""Junta relatórios de desempenho (.json baixados do HTML) e calcula a prioridade de cada favorita.

Uso: python3 consolidar_relatorios.py rel1.json [rel2.json ...] [-o prioridades.json]

Pontuação por favorita (relatórios recentes pesam mais; meia-vida de 30 dias):
  +2 por erro, +1 por branco, +1 por acerto no chute, +1 extra se riscou a correta,
  -1 por acerto seguro. Base 1. Faixas: critica >= 3, atencao >= 1.5, neutra > 0, dominada <= 0
  ou acertos seguros em tudo nos 2 últimos testes em que apareceu.
"""
import json, sys
from datetime import datetime, timezone
from pathlib import Path

MEIA_VIDA = 30.0


def carregar(paths):
    rels, vistos = [], set()
    for p in paths:
        try:
            r = json.loads(Path(p).read_text(encoding="utf-8"))
        except Exception as e:
            print(f"Aviso: não consegui ler {p}: {e}", file=sys.stderr); continue
        if r.get("tipo_arquivo") != "relatorio-desempenho-tec":
            print(f"Aviso: {p} não é um relatório desta skill; ignorado.", file=sys.stderr); continue
        chave = (r.get("id_prova"), r.get("data"))
        if chave in vistos:
            continue
        vistos.add(chave)
        r["_dt"] = datetime.fromisoformat(r["data"].replace("Z", "+00:00"))
        rels.append(r)
    return sorted(rels, key=lambda r: r["_dt"])


def main():
    args = sys.argv[1:]
    out = None
    if "-o" in args:
        i = args.index("-o"); out = args[i + 1]; del args[i:i + 2]
    if not args:
        print(__doc__); sys.exit(2)
    rels = carregar(args)
    if not rels:
        sys.exit("Nenhum relatório válido.")
    agora = datetime.now(timezone.utc)
    fav, ass = {}, {}
    for r in rels:
        w = 0.5 ** (max((agora - r["_dt"]).days, 0) / MEIA_VIDA)
        por_teste = {}
        for q in r.get("questoes", []):
            st, ch, risc = q.get("status"), q.get("chutou"), q.get("riscou_a_correta")
            pts = {"erro": 2, "branco": 1}.get(st, 0) + (1 if st == "acerto" and ch else 0) + (1 if risc else 0) - (1 if st == "acerto" and not ch else 0)
            a = ass.setdefault(q.get("assunto") or "Geral", {"questoes": 0, "acertos_seguros": 0, "erros": 0, "branco": 0, "chutes": 0,
                                                            "pontos_treinados": []})
            a["questoes"] += 1
            a["acertos_seguros"] += st == "acerto" and not ch
            a["erros"] += st == "erro"; a["branco"] += st == "branco"; a["chutes"] += bool(ch)
            # pontos em que falhou (erro, branco ou chute): base do modo sem Tec
            if q.get("ponto_treinado") and (st != "acerto" or ch) and q["ponto_treinado"] not in a["pontos_treinados"]:
                a["pontos_treinados"].append(q["ponto_treinado"])
            fid = q.get("origem_tec")
            if not fid:
                continue
            f = fav.setdefault(fid, {"origem_tec": fid, "grupo_tec": q.get("grupo_tec"), "assunto": q.get("assunto"),
                                     "score": 1.0, "questoes": 0, "acertos_seguros": 0, "acertos_no_chute": 0,
                                     "erros": 0, "branco": 0, "riscou_a_correta": 0, "pontos_treinados": [], "testes": []})
            f["score"] += w * pts
            f["questoes"] += 1
            f["acertos_seguros"] += st == "acerto" and not ch
            f["acertos_no_chute"] += st == "acerto" and bool(ch)
            f["erros"] += st == "erro"; f["branco"] += st == "branco"; f["riscou_a_correta"] += bool(risc)
            if q.get("ponto_treinado") and st != "acerto" and q["ponto_treinado"] not in f["pontos_treinados"]:
                f["pontos_treinados"].append(q["ponto_treinado"])
            por_teste.setdefault(fid, []).append(st == "acerto" and not ch)
        for fid, oks in por_teste.items():
            fav[fid]["testes"].append({"data": r["data"][:10], "seguro_em_tudo": all(oks)})
    for f in fav.values():
        f["score"] = round(f["score"], 2)
        ult = f["testes"][-2:]
        if f["score"] <= 0 or (len(ult) == 2 and all(t["seguro_em_tudo"] for t in ult)):
            f["faixa"] = "dominada"
        elif f["score"] >= 3:
            f["faixa"] = "critica"
        elif f["score"] >= 1.5:
            f["faixa"] = "atencao"
        else:
            f["faixa"] = "neutra"
    res = {
        "relatorios": [{"prova": r.get("prova"), "data": r["data"][:10], **r.get("resumo", {})} for r in rels],
        "favoritas": sorted(fav.values(), key=lambda f: -f["score"]),
        "assuntos": dict(sorted(ass.items(), key=lambda kv: kv[1]["acertos_seguros"] / kv[1]["questoes"])),
    }
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    if out:
        Path(out).write_text(txt, encoding="utf-8"); print(f"Prioridades salvas em {out}")
    print(f"{len(rels)} relatório(s), {len(fav)} favorita(s) com histórico.")
    for f in res["favoritas"]:
        print(f"  {f['origem_tec']:>12}  score {f['score']:>5}  {f['faixa']:<9} {f['assunto'] or ''}")


if __name__ == "__main__":
    main()
```