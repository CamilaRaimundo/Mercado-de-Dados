# Mercado de Dados no Brasil

[![CI](https://github.com/CamilaRaimundo/Mercado-de-Dados/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/CamilaRaimundo/Mercado-de-Dados/actions/workflows/ci.yml)

Parte do [Portfólio de Ciência de Dados](https://github.com/CamilaRaimundo/Portfolio-Ciencia-de-Dados) de Camila Pereira Raimundo. Site do projeto: [mercado-de-dados.vercel.app](https://mercado-de-dados.vercel.app).

Quanto ganha quem trabalha com dados no Brasil, por cargo e senioridade, e
como isso mudou de 2021 a 2025/26 descontada a inflação. É também a base do
meu plano de carreira: de analista de BI para cientista de dados.

> **Dados reais.** Fonte: State of Data Brazil, edições 2021 a 2025/26, Data
> Hackers em parceria com a Bain & Company, github.com/data-hackers-br/state-of-data-brazil,
> licença CC BY-NC-SA 4.0. Versão fixada no commit `e8620de`, com SHA-256
> conferido no download. Acesso em 23/11/2026. A base não é redistribuída
> aqui: o projeto baixa a versão fixada e publica só agregados. IPCA: IBGE,
> SIDRA tabela 1737, que vem junto da fonte.

![Corrigida pelo IPCA, a mediana ficou parada ou caiu em todos os cargos acompanhados.](docs/resultado.png)

## Por que este projeto existe

Para decidir a carreira com número, e não com post de rede social. E porque
pesquisa com salário em faixa é um problema estatístico de verdade: média do
ponto central erra, faixa do topo é aberta, célula pequena não diz nada e
expõe quem respondeu.

## O que está medido

18.623 respostas no recorte (cinco edições), 3.162 na edição 2025/26. Os
números saem de `resultados/resultados.json`.

### Mediana salarial mensal, edição 2025/26

| Cargo | Júnior | Pleno | Sênior | Especialista |
| --- | ---: | ---: | ---: | ---: |
| Analista de BI | R$ 3.469 | R$ 6.040 | R$ 9.043 | n < 30 |
| Analista de Dados | R$ 3.571 | R$ 6.696 | R$ 10.190 | R$ 13.667 |
| Analytics Engineer | n < 30 | R$ 8.714 | R$ 14.000 | n < 30 |
| Cientista de Dados | R$ 5.667 | R$ 9.265 | R$ 14.638 | R$ 17.778 |
| Engenheiro(a) de Dados | R$ 4.389 | R$ 8.923 | R$ 14.214 | R$ 18.818 |
| Eng. de ML / IA | n < 30 | n < 30 | R$ 18.250 | n < 30 |

"n < 30" é célula suprimida. Cada valor tem intervalo de 95% no JSON; por
exemplo, Cientista de Dados Pleno fica entre R$ 8.667 e R$ 9.743 (139
respostas).

### A trilha que eu quero seguir

| Degrau | Mediana | IC 95% | Respostas |
| --- | ---: | ---: | ---: |
| Analista de BI Júnior | R$ 3.469 | 3.038 a 3.875 | 57 |
| Analista de BI Pleno | R$ 6.040 | 5.516 a 6.630 | 81 |
| Analista de BI Sênior | R$ 9.043 | 7.905 a 10.000 | 58 |
| Cientista de Dados Pleno | R$ 9.265 | 8.667 a 9.743 | 139 |
| Cientista de Dados Sênior | R$ 14.638 | 13.810 a 15.610 | 144 |

Leitura: a passagem de BI Pleno para Cientista de Dados Pleno vale cerca de
50% a mais na mediana, e chega ao mesmo patamar de BI Sênior. Ciência de
dados sênior fica 60% acima de BI sênior.

### Salário real, em reais de novembro de 2025

| Cargo e nível | 2021 | 2023 | 2025/26 |
| --- | ---: | ---: | ---: |
| Analista de BI Pleno | 6.463 | 6.148 | 6.040 |
| Analista de Dados Júnior | 4.344 | 3.896 | 3.571 |
| Analista de Dados Pleno | 7.573 | 6.662 | 6.696 |
| Cientista de Dados Pleno | 9.694 | 9.262 | 9.265 |
| Cientista de Dados Sênior | 15.442 | 15.233 | 14.638 |

Corrigida pelo IPCA, a mediana ficou parada ou caiu em todos os cargos e
níveis acompanhados. A maior queda é a de Analista de Dados Júnior: 18% em
termos reais. Os intervalos se sobrepõem em vários pontos, então a leitura
segura é "não subiu acima da inflação", e não um número exato de queda.

### Trabalho remoto

| Edição | 100% remoto |
| --- | ---: |
| 2021 | 56,8% |
| 2022 | 45,8% |
| 2023 | 46,5% |
| 2024/25 | 45,9% |
| 2025/26 | **40,2%** |

Em 2025/26, por cargo: Analista de BI 31,5%, Analista de Dados 35,4%,
Cientista de Dados 49,8%, Engenheiro(a) de Dados 62,4%, Eng. de ML / IA 63,5%.
Para quem quer remoto, a parte técnica da área paga e oferece mais.

### IA generativa

Entre quem respondeu a pergunta em 2025/26, **98% usa alguma ferramenta de
IA generativa** no trabalho. É um público de comunidade de dados, então o
número vale para essa comunidade, não para o mercado inteiro.

## Cinco decisões do projeto

**1. Mediana de dado agrupado, não média do ponto central.** A faixa do topo
("acima de R$ 40.001") não tem centro. A estimativa acha a faixa da pessoa do
meio e interpola dentro dela. Se a pessoa do meio cair na faixa aberta, o
resultado é "acima de", e não um número inventado.

**2. Bootstrap por multinomial.** Cada resposta é uma faixa, então
reamostrar pessoas é sortear quantas caem em cada faixa. São 2.000
reamostragens por célula em milissegundos.

**3. Célula com menos de 30 respostas não sai.** A mediana de 12 pessoas não
fala do mercado, e célula pequena ajuda a reidentificar quem respondeu.

**4. Salário em reais do mesmo mês.** Cada edição é levada a novembro de
2025 pelo IPCA acumulado desde o meio da coleta dela.

**5. Recorte declarado.** Fica de fora quem mora no exterior (ganha em outra
moeda), quem não informou salário e a edição de 2019, que não tem
senioridade.

## Qualidade dos dados

- Rótulos de faixa com erro de digitação no questionário ("de R$ 101/mês a
  R$ 2.000/mês", "de R$ 25.001/mês a R$ 3000/mês") já vêm corrigidos na
  versão harmonizada para 1.000 a 2.000 e 25.000 a 30.000.
- A faixa do topo muda entre edições (acima de 25 mil em 2019, acima de 40
  mil depois). Por isso a comparação começa em 2021.
- A pesquisa é voluntária e divulgada pela comunidade. Ela representa quem
  responde a ela, não uma amostra aleatória do mercado.

## Como rodar

```bash
uv sync --all-groups

uv run python -m mercado_dados baixar      # versão fixada, hash conferido
uv run python -m mercado_dados analisar    # grava resultados/resultados.json
```

## Como testar

```bash
uv run pytest -m "not live"   # base sintética
uv run pytest -m live         # versão fixada de verdade
```

| Grupo | O que prova |
| --- | --- |
| Faixas à mão | mediana no fim da faixa e interpolada; faixa aberta vira "acima de"; ordem não importa; faixa sobreposta recusada |
| Bootstrap | intervalo contém a estimativa, repete com a semente e estreita com mais respostas |
| IPCA à mão | fator de dois meses; mesmo mês sem correção; mês faltando é erro |
| Fonte | só o repositório da fonte, por https; versão diferente não é gravada; arquivo alterado é detectado |
| Análise | recorte certo; célula pequena suprimida; nenhuma resposta individual no JSON |

## Autora

Camila Pereira Raimundo. [LinkedIn](https://www.linkedin.com/in/camila-pereira-raimundo)
