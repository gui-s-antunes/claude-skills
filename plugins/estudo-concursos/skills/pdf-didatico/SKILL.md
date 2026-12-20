---
name: pdf-didatico
description: >
  Transforma um trecho de um documento de estudo (PDF de apostila, livro, artigo, slides)
  em um NOVO PDF didático e visual, que explica o mesmo assunto de forma muito mais fácil
  de entender: linguagem simples, analogias, exemplos e exercícios resolvidos ao longo do
  texto, pesquisa na internet para enriquecer a explicação, exercícios estilo prova ao
  final com gabarito comentado e referências. Use esta skill sempre que o usuário enviar
  ou mencionar um PDF de estudo e pedir para "facilitar", "simplificar", "explicar melhor",
  "reescrever de forma mais fácil", "deixar mais didático", "criar uma versão mais simples",
  "não estou entendendo essa apostila/capítulo", ou pedir "um PDF explicando X" a partir de
  um material. Também quando pedir um material didático novo sobre um assunto de um PDF que
  ele já tem. O produto final é sempre um novo arquivo PDF — se o usuário quer flashcards,
  quiz interativo ou resumo em texto na conversa, outras skills servem melhor.
---

# PDF Didático

Transformar um trecho de material de estudo em um novo PDF que ensina o mesmo conteúdo de
um jeito muito mais fácil de entender. O leitor típico é alguém estudando sozinho (concurso,
faculdade, certificação) que achou o material original árido demais. O objetivo não é
resumir — é **ensinar melhor**: o PDF gerado deve funcionar como um bom professor particular
em papel.

## Etapa 0 — Perguntar antes de começar

Um PDF de estudo pode carregar dezenas de assuntos diferentes; trabalhar o documento inteiro
de uma vez produz material raso e enorme. Por isso, antes de qualquer processamento, pergunte
ao usuário (com AskUserQuestion quando disponível, ou em texto):

1. **Assunto**: qual tema específico ele quer que seja facilitado (ex.: "Hidrostática —
   Teorema de Stevin", não "Física").
2. **Páginas**: quais páginas do PDF cobrem esse assunto. Se ele não souber, extraia o
   sumário ou faça uma varredura rápida do texto e proponha o intervalo você mesmo,
   confirmando com ele.
3. **Profundidade**: *explicação completa* (ensina do zero, com calma, mais longa) ou
   *resumo didático* (o essencial simplificado, para revisão). Isso muda o tamanho e o tom
   do documento.
4. **Contexto** (opcional, mas valioso): para qual prova/concurso/disciplina ele está
   estudando. Isso orienta a pesquisa de questões reais e o nível da linguagem.

Se a conversa já contém essas respostas (ex.: o usuário já disse "capítulo de Mecânica dos
Fluidos, páginas 20 a 35, para o concurso da Petrobras"), não pergunte de novo — confirme em
uma linha e siga.

## Etapa 1 — Extrair e entender o trecho

Extraia apenas as páginas indicadas (ex.: `pdftotext -f INICIO -l FIM arquivo.pdf saida.txt`;
se o PDF for escaneado e vier texto vazio, aplique OCR — consulte a skill `pdf` para os
detalhes de manipulação). Leia o trecho inteiro antes de escrever qualquer coisa e produza
para si um mapa do conteúdo:

- Conceitos e definições apresentados, na ordem em que se apoiam uns nos outros;
- Fórmulas e o significado de cada símbolo;
- Os pontos que um iniciante provavelmente vai achar difíceis (abstrações sem exemplo,
  saltos lógicos, jargão não explicado) — são exatamente esses pontos que o novo PDF
  precisa atacar melhor que o original.

O novo PDF deve cobrir **todo** o conteúdo do trecho, não só uma parte: o usuário vai
estudar por ele no lugar do original.

## Etapa 2 — Pesquisar na internet

A pesquisa é o que faz o material gerado ser melhor que uma simples paráfrase do original.
Use WebSearch/WebFetch para buscar, sobre o assunto:

- **Explicações alternativas e analogias consagradas** — como bons professores e sites
  educativos costumam explicar esse tema;
- **Erros comuns e pegadinhas** — o que estudantes costumam confundir (isso vira caixa de
  "Atenção" no documento);
- **Aplicações reais** — onde o conceito aparece na prática (isso motiva o leitor);
- **Questões de provas anteriores** sobre o tema, priorizando a banca/prova do contexto do
  usuário quando informado.

Guarde título e URL de cada fonte efetivamente usada — elas alimentam a seção de
Referências. Regra de honestidade: **nunca atribua a uma banca uma questão que você não
encontrou de fato**. Se não achar questões reais, escreva questões inéditas "no estilo da
banca" e diga isso claramente no documento. Se a pesquisa na web estiver indisponível,
prossiga só com o material original e avise o usuário de que as referências externas ficaram
de fora.

## Etapa 3 — Escrever o conteúdo didático

Escreva o documento em HTML usando `assets/template.html` como base (ele já traz todo o CSS
e as caixas prontas). Estrutura obrigatória:

1. **Capa** — título do assunto, material de origem (nome do PDF + páginas), data, e a
   profundidade escolhida.
2. **Mapa do assunto** — meia página a uma página: o que o leitor vai aprender, em que
   ordem, e por que isso importa (onde cai na prova / onde se usa). Um leitor que sabe para
   onde está indo aprende mais rápido.
3. **Seções de conteúdo** — uma por conceito ou grupo de conceitos, na ordem lógica de
   dependência (não necessariamente a ordem do original, se o original for confuso).
4. **Exercícios de fixação** — ao final, 6 a 10 questões em estilo de prova.
5. **Gabarito comentado** — em seção separada dos enunciados (para o leitor tentar antes de
   ver a resposta), com resolução completa, não apenas a letra certa.
6. **Referências** — lista numerada: primeiro o material original (arquivo e páginas),
   depois cada fonte da web (título + URL) e cada prova de onde vieram questões reais.

### Princípios de escrita (o que torna o texto realmente mais fácil)

- **Do concreto para o abstrato.** Apresente um exemplo numérico ou uma situação do
  cotidiano *antes* da definição formal, não depois. "Você mergulha na piscina e sente a
  pressão nos ouvidos aumentar" prepara o Teorema de Stevin melhor que a fórmula.
- **Linguagem de conversa, rigor de livro.** Frases curtas, voz ativa, segunda pessoa
  ("note que", "você vai perceber"). Simplificar a linguagem nunca autoriza imprecisão
  técnica: os termos corretos aparecem, mas sempre explicados na primeira vez.
- **Toda fórmula é desmontada.** Na primeira aparição de uma fórmula, explique o que cada
  símbolo significa e o que a fórmula "diz" em palavras. Use a notação matemática do
  template (KaTeX) — nunca fórmula como texto puro tipo "P = p*g*h".
- **Exemplos ao longo do texto, não só no fim.** Cada conceito importante ganha pelo menos
  um exemplo. Nos conceitos centrais ou mais difíceis, inclua um **exercício resolvido no
  meio da seção** (caixa própria do template), com o raciocínio passo a passo — inclusive o
  passo "como eu decido qual fórmula usar", que é onde os alunos travam.
- **Antecipe as confusões.** Cada pegadinha ou erro comum encontrado na pesquisa vira uma
  caixa de "Atenção" no ponto exato do texto onde a confusão nasceria.
- **Analogias e mnemônicos** entram em caixas de "Dica" quando ajudarem a fixar — sem
  forçar: uma analogia ruim atrapalha mais que ajuda.
- **Diagramas quando o conceito for espacial ou de fluxo.** Use SVG inline simples (setas,
  blocos, eixos) quando um desenho explicar melhor que um parágrafo. Não desenhe por
  desenhar.

### Exercícios finais

- Formato da banca do contexto do usuário quando conhecido (múltipla escolha estilo
  Cesgranrio/FGV, certo-errado estilo Cebraspe...); senão, múltipla escolha com 5
  alternativas.
- Dificuldade crescente: comece com aplicação direta, termine com questões que combinam
  conceitos.
- Questões reais encontradas na pesquisa entram identificadas ("(Cesgranrio — Petrobras
  2023)"); as inéditas entram como "(Inédita, estilo Cesgranrio)".
- No gabarito comentado, além de resolver, aponte por que cada alternativa errada é
  tentadora — é aí que o leitor aprende a não cair.

### Calibrando o tamanho

- *Explicação completa*: tipicamente 8–20 páginas para um trecho de capítulo. Não tenha
  pressa de comprimir — o leitor pediu para ser ensinado.
- *Resumo didático*: tipicamente 3–6 páginas. Corte exemplos redundantes, mantenha as
  caixas de Atenção e pelo menos um exercício resolvido; os exercícios finais podem cair
  para 4–6.

## Etapa 4 — Gerar e entregar o PDF

1. Preencha o template e salve o HTML no diretório de trabalho.
2. Gere o PDF com o script pronto (usa o Chromium já instalado no ambiente e adiciona
   numeração de página automaticamente):

   ```bash
   python <caminho-da-skill>/scripts/gerar_pdf.py conteudo.html saida.pdf
   ```

3. **Confira antes de entregar**: converta 2–3 páginas do PDF gerado em imagem
   (`pdftoppm -png`) e abra-as via Read. Verifique se as fórmulas renderizaram (a skill
   traz o KaTeX embutido em `assets/katex/`, o script já o injeta automaticamente), se
   nenhuma caixa foi cortada no meio por quebra de página e se capa e mapa estão corretos.
   Corrija e regenere se necessário.
4. Nomeie o arquivo pelo assunto (ex.: `Hidrostatica_Didatico.pdf`) e entregue com
   SendUserFile, com uma linha dizendo o que o documento cobre.

Ao final, ofereça em uma linha continuar com o próximo assunto do mesmo PDF.
