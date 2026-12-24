# Guia de estudo do Mercado de Dados

Projeto curto em código e cheio de estatística aplicada. Em entrevista, ele
mostra que você sabe desconfiar do dado antes de fazer o gráfico, e serve de
conversa sobre a própria carreira: "por que ciência de dados?" tem resposta
com número.

## Ordem de leitura

1. `src/mercado_dados/domain/faixas.py`: mediana agrupada e bootstrap.
2. `src/mercado_dados/domain/inflacao.py`.
3. `src/mercado_dados/application/analise.py`: recorte e perguntas.
4. `src/mercado_dados/infrastructure/fonte.py`: versão fixada e licença.
5. `tests/unit/test_faixas_e_inflacao.py`.

## Conceitos

### Dado agrupado (em faixa)

Quando só se sabe o intervalo de cada resposta. A média do ponto central é o
atalho comum e tem dois problemas: a faixa aberta do topo não tem centro, e a
média é puxada pelas respostas altas.

### Mediana de dado agrupado

Ache a faixa onde está a pessoa do meio e interpole: `início + (n/2 -
acumulado antes) / n da faixa × largura`. A hipótese é que as respostas se
espalham por igual dentro da faixa.

### Bootstrap

Reamostra os dados com reposição milhares de vezes e recalcula a estatística
a cada vez. O intervalo de 95% é o miolo dessas estimativas. Aqui, como cada
resposta é uma faixa, sortear as contagens por uma multinomial é a mesma
coisa e muito mais rápido.

### Supressão de célula pequena

Regra de estatística oficial e de privacidade: célula com poucas respostas
não é publicada. Aqui o mínimo é 30.

### Salário real

Valor nominal corrigido pela inflação para um mesmo mês. Fator: o produto de
`(1 + IPCA do mês)` de cada mês entre a origem e o destino.

### Viés de seleção

A pesquisa é respondida por quem quer responder, divulgada pela comunidade.
Ela é ótima para comparar cargos entre si, e fraca para dizer "o salário do
Brasil".

### Licença CC BY-NC-SA

Pode usar, adaptar e analisar com crédito, sem fim comercial, e base
derivada vai com a mesma licença. Por isso o projeto não versiona a base:
baixa a versão fixada e publica só agregados.

## Perguntas de entrevista, com a resposta

**"Como você calcula mediana quando o salário vem em faixa?"**
Mediana de dado agrupado, com interpolação na faixa da pessoa do meio. Se ela
cair na faixa aberta, digo "acima de" em vez de inventar um número.

**"Como você sabe se a diferença entre dois cargos é real?"**
Intervalo de 95% por bootstrap em cada célula. Cientista de Dados Pleno vai de
R$ 8.667 a R$ 9.743, e Analista de BI Pleno, de R$ 5.516 a R$ 6.630: não se
sobrepõem.

**"O salário da área subiu?"**
Em valor nominal, sim; em valor real, não. Corrigindo pelo IPCA para
novembro de 2025, a mediana de todos os cargos acompanhados ficou parada ou
caiu entre 2021 e 2025/26.

**"Por que você tirou algumas células?"**
Menos de 30 respostas: a mediana não diz nada, e a célula pequena pode
identificar quem respondeu.

**"Por que ciência de dados?"**
Pela própria base: de BI Pleno para Cientista Pleno, a mediana sobe cerca de
50%, e a parte técnica da área tem mais vaga remota (50% contra 32% em BI).

## Exercícios

1. Calcule a média do ponto central (usando 50 mil para a faixa aberta) e
   compare com a mediana agrupada. Explique a diferença.
2. Mude o mínimo de célula para 50 e veja quais células somem.
3. Faça a evolução real para Engenheiro(a) de Dados Pleno.
