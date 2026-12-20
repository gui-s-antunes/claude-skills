# Perfil das bancas

Use como guia de estilo. As bancas variam entre editais — se o usuário informar algo do edital dele (número de alternativas, penalidade), isso prevalece sobre este arquivo.

## Sumário
- CEBRASPE (antigo CESPE/UnB)
- FGV
- FCC
- Cesgranrio
- Vunesp
- IBFC
- Quadrix
- Instituto AOCP
- IDECAN
- Consulplan
- Fundatec
- Banca não listada

---

## CEBRASPE (antigo CESPE/UnB)
- **Tipo:** `certo_errado` (itens para julgar como Certo ou Errado). Algumas provas têm também múltipla escolha com 5 alternativas — use só se o usuário pedir.
- **Pontuação:** `{"acerto": 1, "erro": -1, "branco": 0}` — uma errada anula uma certa. Deixar em branco é estratégico; a página HTML mostra a nota líquida.
- **Estrutura:** frequentemente um texto-base ou "situação hipotética" seguido de vários itens ("Considerando a situação hipotética acima, julgue os itens a seguir."). Itens soltos começam com "Acerca de X, julgue o item a seguir." ou "Com relação a X, julgue o próximo item.".
- **Estilo do item:** uma afirmação única, direta, de uma a três frases. O erro costuma estar em um detalhe: troca de um termo técnico, extrapolação ("sempre", "em qualquer hipótese", "exclusivamente"), inversão de regra e exceção, prazo ou quórum trocado, atribuição de competência a órgão errado, conceito correto aplicado ao instituto errado.
- **Itens certos** são muitas vezes cópia quase literal da lei/doutrina, ou uma aplicação correta a um caso concreto. Itens "incompletos" geralmente são considerados certos pela banca — evite itens cuja correção dependa disso, a menos que queira treinar essa pegadinha (e explique no comentário).
- **Comentário:** aponte exatamente a palavra/trecho que torna o item errado e reescreva a versão correta.

## FGV
- **Tipo:** `multipla_escolha`, 5 alternativas (A–E).
- **Pontuação:** sem penalidade.
- **Estilo:** enunciados longos, muitas vezes com caso concreto detalhado (nomes de personagens, órgãos fictícios, datas). Cobra interpretação e aplicação, não só decoreba. Em Português, textos longos e questões sobre sentido, coesão e reescritura.
- **Formatos típicos:** "Assinale a afirmativa correta.", "Analise as afirmativas a seguir. I… II… III… Está correto o que se afirma em", alternativas do tipo "I, apenas / II e III, apenas / I, II e III". Também "Assinale V para a afirmativa verdadeira e F para a falsa. As afirmativas são, respectivamente," com alternativas "V – F – V".
- **Distratores:** muito próximos entre si; diferenças de uma palavra; alternativas que seriam corretas em outro contexto do caso.

## FCC
- **Tipo:** `multipla_escolha`, 5 alternativas (A–E).
- **Pontuação:** sem penalidade.
- **Estilo:** forte apego à letra da lei e ao texto literal; enunciados mais curtos e objetivos. "Considere: I… II… III… Está correto o que consta APENAS em", "Conforme a Lei nº X, é correto afirmar:", "De acordo com…, … deverá …". Gosta de lacunas: "… é de ______ dias." com alternativas numéricas.
- **Distratores:** trocas de prazos, números, competências e expressões da lei ("poderá" × "deverá", "vedado" × "facultado").

## Cesgranrio
- **Tipo:** `multipla_escolha`, 5 alternativas (A–E). Banca típica de Petrobras, Banco do Brasil, Caixa, Transpetro, BNDES.
- **Pontuação:** sem penalidade (conferir edital).
- **Estilo:** enunciados médios, contextualizados em situações de empresa/banco ("Um funcionário de uma empresa de petróleo…"), boa dose de questões de aplicação e cálculo nas áreas técnicas. Em conhecimentos técnicos, cobra conceito + aplicação prática (equipamentos, procedimentos, normas de segurança, unidades).
- **Formatos:** "A respeito de X, verifica-se que", "Nesse contexto, conclui-se que", assertivas I/II/III com "É(São) correta(s) APENAS a(s) afirmativa(s)".

## Vunesp
- **Tipo:** `multipla_escolha`, 5 alternativas (A–E) (algumas provas com 4 — confirme se o usuário souber).
- **Pontuação:** sem penalidade.
- **Estilo:** objetiva, linguagem simples, muita lei seca em concursos de SP (TJ-SP, Polícia Civil-SP, prefeituras). Casos curtos. Português com textos jornalísticos e questões de gramática tradicional.

## IBFC
- **Tipo:** `multipla_escolha`, 4 ou 5 alternativas conforme o edital (padrão: 5).
- **Pontuação:** sem penalidade.
- **Estilo:** enunciados curtos, cobrança literal, muitas questões de "assinale a alternativa correta/incorreta" e de V/F em sequência ("Assinale a alternativa que apresenta a sequência correta, de cima para baixo.").

## Quadrix
- **Tipo:** pode ser `certo_errado` (estilo CEBRASPE, comum em conselhos profissionais) ou `multipla_escolha` com 5 alternativas. Pergunte se não ficar claro; padrão: `certo_errado`.
- **Pontuação:** C/E costuma ter penalidade (`erro: -1`); múltipla escolha sem penalidade.
- **Estilo:** muito parecido com CEBRASPE nos itens C/E; textos-base com notícias e situações.

## Instituto AOCP
- **Tipo:** `multipla_escolha`, 5 alternativas.
- **Pontuação:** sem penalidade.
- **Estilo:** literal, com preferência por "Assinale a alternativa correta." e pelo formato de assertivas I a IV. Muita cobrança de legislação específica do órgão.

## IDECAN
- **Tipo:** `multipla_escolha`, 4 ou 5 alternativas (padrão: 5). Em alguns concursos recentes adotou Certo/Errado — use se o usuário pedir.
- **Pontuação:** sem penalidade na múltipla escolha.
- **Estilo:** objetivo e literal; situações-problema curtas.

## Consulplan
- **Tipo:** `multipla_escolha`, 4 alternativas (A–D) na maioria das provas.
- **Pontuação:** sem penalidade.
- **Estilo:** enunciados de tamanho médio, contextualizados; boa quantidade de questões de assertivas e de sequência V/F.

## Fundatec
- **Tipo:** `multipla_escolha`, 5 alternativas.
- **Pontuação:** sem penalidade.
- **Estilo:** comum no RS; cobrança literal, V/F em sequência e lacunas "Assinale a alternativa que preenche, correta e respectivamente, as lacunas".

## Banca não listada
- Se tiver WebSearch, procure uma prova recente da banca para confirmar número de alternativas e se há penalidade.
- Sem essa informação: `multipla_escolha`, 5 alternativas, sem penalidade, enunciados de tamanho médio, mistura de questões diretas, de caso concreto e de assertivas. Diga ao usuário, em uma linha, qual padrão assumiu.
