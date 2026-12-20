---
name: "revisao-do-dia"
description: "Monta a sessão de estudo do dia: revisões pendentes da revisao-espacada, cadernos do Tec Concursos abertos no navegador (para quem usa o Tec), questões em HTML por assunto e, no fim, revisões marcadas, relatórios guardados no Google Drive e, se o usuário quiser, PDFs com a resolução do que errou. Use quando o usuário pedir para começar ou montar o estudo do dia, disser que terminou os estudos de hoje, ou pedir para configurar ou mudar a configuração dos estudos."
---

# Revisão do dia

Orquestra peças que já existem, sem duplicar o que cada uma faz:

| Peça | Responsável por |
|---|---|
| `estudos-config.json` (veja `references/configuracao.md`) | tudo o que é do usuário: fuso, pasta do Drive, navegador, site de questões, pasta de cadernos, concurso e banca |
| skill `revisao-espacada` | o que está pendente hoje; marcar como revisado; espelho do CSV no Google Drive |
| navegador + Tec Concursos (só se `plataforma` estiver configurada) | abrir (ou criar) o caderno de cada assunto, uma aba por assunto |
| skill `questoes-favoritas-tec` (modo por assunto) | gerar um HTML de questões por assunto; buscar e guardar relatórios no Drive |
| skill `resolucao-dos-erros` | no fechamento, se ele quiser: um PDF por teste com a resolução do que errou, deixou em branco ou chutou |

A sessão tem duas metades, que podem acontecer com horas de intervalo, na mesma conversa:

1. **Abertura** (Passos 1 a 5): pendências → cadernos abertos → questões geradas.
2. **Fechamento** (Passo 6): o usuário volta, diz o que estudou e anexa os relatórios; se quiser, recebe os PDFs de resolução.

Neste arquivo, `{campo}` é um valor do `estudos-config.json` (ex.: `{drive.raiz}`, `{plataforma.pasta_cadernos.id}`).

## Passo 0 — Preparar

1. **Configuração.** Leia `references/configuracao.md` e carregue o `estudos-config.json` como ele manda. Se não existir, faça a configuração inicial descrita lá antes de seguir. Se o usuário só pediu para configurar ou mudar a configuração, faça isso e pare.
2. Crie a lista de tarefas (TaskCreate): pendências → cadernos → perguntas → abrir abas → gerar questões → entregar → fechamento → PDFs de resolução. Sem `plataforma`, deixe de fora "cadernos" e "abrir abas".
3. Com `plataforma`: carregue o navegador de `{navegador.preferido}` como a seção "Navegador" de `configuracao.md` explica. Carregue também as ferramentas do Google Drive.
4. Rode o Passo 1 e o início do Passo 2 **em paralelo**: um não depende do outro.

Ao carregar as outras skills, passe a configuração junto, para elas não lerem o arquivo de novo.

## Passo 1 — Pendências do dia

Carregue a skill `revisao-espacada` (ferramenta Skill) e siga as regras dela para acessar o CSV. Rode `due --csv`.

- Nada pendente: diga em uma linha, com a próxima data agendada, e pare.
- Assunto sem `materia` no CSV: com `plataforma`, tente deduzir pelo caderno no Passo 2. Se achar, grave com `set <id> --materia "<Matéria>"`. Sem `plataforma`, siga sem matéria (as questões e a pasta do Drive usam "Geral").

Mostre a lista curta (atrasados primeiro), como a `revisao-espacada` faz.

## Passo 2 — Achar os cadernos (só leitura)

**Sem `plataforma`: pule este passo.**

1. Abra uma aba nova nos cadernos da pasta (`https://www.tecconcursos.com.br/questoes/pastas/{plataforma.pasta_cadernos.id}`). Leia com `get_page_text` (ou `read_page`/`find` se a lista estiver em componentes). Login e verificação de robô: siga a seção "Navegador" de `configuracao.md`.
2. Monte a lista `{nome do caderno, url}` de todos os cadernos da pasta (percorra a paginação, se houver).
3. Para cada pendência, procure o caderno com o nome do modelo `{plataforma.nome_caderno}` (ex.: `Matemática: Porcentagem`). Compare sem acento, sem maiúsculas e sem espaços extras:
   - igual → achou;
   - senão, um contém o outro (ex.: `Matemática: Porcentagem e juros` para "Porcentagem") → achou, se for o único;
   - mais de um candidato → guarde para perguntar;
   - nenhum → guarde como **caderno faltando**.
   - Sem matéria no CSV: compare só a parte que corresponde ao assunto.

## Passo 3 — Uma rodada de perguntas

Faça **uma única** chamada de `AskUserQuestion` (até 4 perguntas), só com o que faltar:

1. **Banca** — "Em qual modelo de prova gero as questões?" Opções: `CEBRASPE (Certo/Errado)`, `FGV`, `FCC`, `Cesgranrio`. Se `{concurso.banca}` existir, ela vem primeiro com "(Recomendado)" e, no `description`, "banca de {concurso.nome}"; se não for uma das quatro, ela substitui a última da lista. Sem concurso, nenhuma opção leva "(Recomendado)". No `description` de cada uma, o formato (ex.: "5 alternativas A–E", "Certo/Errado, erro anula acerto"). Vale para todos os assuntos de hoje; bancas diferentes, ele digita.
2. **Quantidade** — "Quantas questões por assunto?" `5`, `10`, `15`, `20`, com "(Recomendado)" na opção igual a `{questoes.quantidade_padrao}` (se não for uma delas, troque a mais próxima por ela).
3. **Cadernos faltando** (só com `plataforma` e se houver) — "Não achei caderno para: X, Y. O que faço?" Opções: `Criar para mim` (description: "crio na pasta {plataforma.pasta_cadernos.nome} com o nome {modelo}"), `Eu crio manualmente` ("aviso quando estiver pronto"), `Seguir sem caderno`. Respostas diferentes por assunto, ele digita.
4. **Quais assuntos hoje** (só se houver mais de 4 pendências) — multiSelect com os 4 mais atrasados; avise no texto da pergunta que os demais entram também, a menos que ele diga o contrário. Com até 4 pendências, faça todas sem perguntar.

Ambiguidade de caderno (mais de um candidato) entra como pergunta no lugar da 4, ou numa segunda chamada se não couber.

## Passo 4 — Abrir as abas (e criar cadernos)

**Sem `plataforma`: pule este passo.**

**Uma aba por assunto**, na ordem das pendências (atrasados primeiro): nova aba + `navigate` para a URL do caderno. Deixe as abas abertas; elas são para o usuário. Não resolva questões nem mude nada nos cadernos.

**Caderno faltando, opção "Criar para mim"** — a resposta do usuário é a autorização para criar exatamente esses cadernos:
1. Abra `https://www.tecconcursos.com.br/questoes/filtrar?idPasta={plataforma.pasta_cadernos.id}`.
2. Na lista de matérias do site, ache a matéria; dentro dela, o assunto. Use `find`/`read_page` e screenshot quando a árvore não estiver clara. O nome no site raramente é idêntico ao do CSV: se houver mais de um assunto parecido, mostre as opções ao usuário e pergunte antes de criar.
3. Aplique o filtro, mande gerar/salvar o caderno com o nome do modelo `{plataforma.nome_caderno}` (matéria e assunto do CSV) e confira que ele ficou na pasta `{plataforma.pasta_cadernos.nome}`.
4. Recarregue a página da pasta para pegar a URL e abra o caderno em sua própria aba.
5. Se o site pedir algo que você não consegue fazer (plano, limite, verificação), pare e passe o assunto para "Eu crio manualmente".

**Opção "Eu crio manualmente"**: siga com os outros assuntos; quando ele avisar "pronto", recarregue a pasta, ache o caderno e abra a aba. Se ele não avisar até o Passo 5, gere as questões mesmo assim (sem complemento do caderno).

Ao terminar, diga em uma linha quantas abas abriu e quais cadernos criou.

## Passo 5 — Gerar as questões

Carregue a skill `questoes-favoritas-tec` e use o **modo por assunto**, passando:
- a configuração carregada no Passo 0;
- a lista `{materia, assunto, caderno_url}` dos assuntos de hoje (`caderno_url` vazio se não houver; sem `plataforma`, sempre vazio);
- a banca e a quantidade do Passo 3 (ela não pergunta de novo);
- o formato `{questoes.formato}` (padrão HTML, que é o que gera o relatório de desempenho).

Com `plataforma`, ela reaproveita a aba já aberta, busca os relatórios anteriores no Drive, captura as favoritas de cada assunto (completando com o caderno) e gera as questões. Sem `plataforma`, ela gera pelo assunto e pelos relatórios anteriores. Nos dois casos, sai um HTML por assunto com o nome `AAAA-MM-DD - Matéria - Assunto - Banca.html`, enviado assim que fica pronto.

Encerre a abertura com uma mensagem curta:
- assuntos de hoje, abas abertas (se houver) e HTMLs enviados (uma linha cada);
- o que ficou pendente (caderno a criar, imagem ilegível, limite do plano);
- o pedido do fechamento: **"Quando terminar, me diga quais assuntos você estudou e anexe os relatórios (.json) dos testes. Eu marco a revisão, guardo os relatórios no seu Google Drive e, se quiser, te mando um PDF com a resolução do que você errou, deixou em branco ou chutou."**

## Passo 6 — Fechamento

Gatilhos: o usuário volta dizendo que terminou ("terminei", "estudei X e Y", "revisei tudo"), anexa relatórios, ou chama a skill de novo no mesmo dia com a sessão aberta. Se for outra conversa, carregue a configuração de novo (Passo 0, item 1).

1. **Assuntos estudados.** Se ele já disse quais, use. Senão, pergunte com `AskUserQuestion` multiSelect: "Quais assuntos de hoje você estudou?", com os assuntos da abertura (até 4 por pergunta, várias perguntas se precisar).
2. **Revisões.** Para cada um, `done <id>` pela `revisao-espacada` (com o espelho no Drive que ela faz). Os que ele não estudou continuam pendentes, sem mexer; se ele pedir, use `snooze`.
3. **Relatórios.** Para cada relatório anexado, siga o Passo 10 da `questoes-favoritas-tec` (sobe para `{drive.raiz}/testes/<Matéria>/`). Assunto estudado sem relatório: peça uma vez ("Falta o relatório de X; quer anexar agora?"). Se ele não tiver feito o teste, siga sem.
4. **Resumo final** em poucas linhas: próxima data de cada assunto revisado, relatórios guardados (nome e pasta) e, se os relatórios mostrarem, o assunto que mais pesou. Se algo saiu só no Drive porque o computador não respondeu, diga que sincroniza na próxima vez.
5. **PDFs de resolução.** Logo depois do resumo, faça **uma** chamada de `AskUserQuestion`, multiSelect: "Quer um PDF com a resolução das questões que você errou, deixou em branco ou chutou? (um PDF por teste)". Use uma opção por relatório anexado, com o label `Matéria: Assunto` e, no `description`, a contagem tirada das questões do relatório (campos `status` e `chutou`), por exemplo "3 erros · 1 em branco · 2 chutes". Com mais de 4 relatórios, divida em várias perguntas na mesma chamada. Relatório sem nada para resolver (gabaritou sem chutar) fica fora da pergunta; se todos estiverem assim, não pergunte. Nenhuma opção marcada quer dizer que ele não quer: encerre.
   Para os testes escolhidos, carregue a skill `resolucao-dos-erros` e passe a configuração e os relatórios (a prova de cada teste costuma estar no diretório de trabalho desde a abertura). Ela gera um PDF por teste, guarda em `{drive.raiz}/resolucoes/<Matéria>/` e envia cada um no chat assim que fica pronto.

Assuntos novos que ele mencionar ("hoje também estudei Z pela primeira vez") vão para `add` da `revisao-espacada`, com `--materia` se ele disser.

## Princípios

- **Nada do usuário no texto da skill.** Pastas, ids, caminhos, fuso, banca e navegador vêm sempre do `estudos-config.json`.
- **Uma pergunta por vez, todas juntas.** Concentre as perguntas no Passo 3; não interrompa a abertura com confirmações.
- **Leitura antes de escrita.** No Tec, só cria caderno com o "sim" do usuário; nunca responde questão, nunca altera favoritos nem cadernos existentes.
- **Cada skill cuida do seu arquivo.** O CSV é sempre tocado pela `revisao-espacada`; os relatórios e as provas, pela `questoes-favoritas-tec`; os PDFs de resolução, pela `resolucao-dos-erros`; o `estudos-config.json`, pelas regras de `configuracao.md`. Esta skill só coordena.
- **Se uma peça falhar, as outras seguem.** Navegador fora do ar → siga a seção "Navegador" de `configuracao.md`; se não der, gere as questões só pelo assunto (sem favoritas) e avise. Drive fora do ar → siga só com o local e diga o que ficou sem cópia. Computador desligado → revisões pela cópia do Drive.
- **Mensagens curtas.** O usuário quer estudar, não ler relatório de execução.
