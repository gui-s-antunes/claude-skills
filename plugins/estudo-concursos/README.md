# Estudo para concursos

Monta a sua sessão de estudo do dia e fecha o ciclo depois que você estuda.

1. **Abertura** — diga "começar o estudo do dia". O Claude vê quais assuntos estão para revisar hoje, abre no navegador os seus cadernos do Tec Concursos (se você usa o Tec) e gera, para cada assunto, uma página de questões inéditas no estilo da sua banca.
2. **Fechamento** — diga "terminei" e anexe os relatórios que as páginas de questões geram. O Claude marca as revisões, guarda os relatórios no seu Google Drive e, se você quiser, faz um PDF com a resolução comentada do que você errou, deixou em branco ou chutou.

A cada rodada, os relatórios anteriores fazem as questões novas focarem nos pontos em que você mais erra.

## O que vem no plugin

| Skill | O que faz |
|---|---|
| `revisao-do-dia` | coordena a sessão inteira (abertura e fechamento) e a configuração |
| `revisao-espacada` | lista de revisões com intervalos crescentes (1, 3, 7, 14, 30 dias e depois dobrando) |
| `questoes-favoritas-tec` | questões parecidas com as suas favoritas do Tec, ou geradas só pelo assunto |
| `resolucao-dos-erros` | PDF de resolução por teste |
| `questoes-concurso` | geração e páginas de questões no estilo de cada banca (usada pelas outras) |
| `pdf-didatico` | modelo visual dos PDFs; também transforma trechos de apostila em material mais fácil |
| `destrinchar-matematica` | método de explicação passo a passo das questões de cálculo |

## O que você precisa

- **Google Drive conectado ao Claude** (obrigatório): é onde ficam a configuração, as revisões, os relatórios, as provas e os PDFs, na pasta `Claude Estudos`.
- **Tec Concursos** (opcional): sem ele, as questões são geradas pelo assunto e pelos seus relatórios.
- **Extensão Claude in Chrome** (opcional, recomendada para quem usa o Tec): o Claude usa o login que você já tem no Chrome. A alternativa é o navegador embutido do app, mas nele o login do Tec cai sempre que você usa o Tec em outro navegador, e é preciso entrar de novo.
- **App Claude no computador** (opcional): só se quiser uma cópia da lista de revisões numa pasta do computador.

## Primeiro uso

Na primeira vez, o Claude faz cinco perguntas rápidas (se usa o Tec, qual navegador, concurso, banca e onde guardar as revisões) e, se você usa o Tec, pergunta em qual pasta ficam os cadernos. As respostas ficam no arquivo `estudos-config.json`, dentro da pasta `Claude Estudos` do seu Drive.

Para mudar algo depois, peça "muda minha configuração de estudos" (por exemplo: "troca a pasta do Tec", "agora estudo para o concurso X", "usa o navegador embutido").

## Para quem mantém o plugin

- Nenhuma skill guarda dado pessoal no próprio texto: pastas, ids, caminhos, fuso, banca e navegador vêm do `estudos-config.json`.
- O formato da configuração e o roteiro da configuração inicial estão em `references/configuracao.md`. Há uma cópia idêntica em `revisao-do-dia`, `revisao-espacada`, `questoes-favoritas-tec` e `resolucao-dos-erros`: ao mudar uma, mude as quatro.
- Os scripts recebem o fuso pela variável `TZ` e os intervalos de revisão pela variável `INTERVALOS`.

## Instalar

No Claude: página Plugins › "Add" › "Add marketplace" › `gui-s-antunes/claude-skills`. No Claude Code:

```
/plugin install estudo-concursos --marketplace gui-s-antunes/claude-skills
```
