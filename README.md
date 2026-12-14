# O salário mínimo compra 2,97 vezes o que comprava em 1994, e de janeiro a dezembro perdeu em média 5% (2010 a 2025)

Português | [English](README.en.md)

| Desde o início do real | |
|---|---:|
| Salário mínimo em out/2026 | R$ 1.621,00 |
| O de jul/1994 (R$ 64,79) em preços de out/2026, pelo IPCA | R$ 545,15 |
| Quanto o de hoje compra perto do de 1994 | 2,97 vezes (ganho real de 197%) |
| Anos com ganho real, com perda e só com reposição (1994 a 2026) | 24, 6 e 3 |
| Perda média de janeiro a dezembro (ciclos de 2010 a 2025) | 5,0%, cerca de R$ 81 por mês |
| Intervalo de 95% dessa média (bootstrap) | 4,1% a 6,0% |

No [painel](https://carvalhoo3.github.io/salario-minimo-poder-de-compra/painel.html) dá para escolher o ano de partida e trocar o IPCA pelo INPC.

![Salário mínimo corrigido pelo IPCA desde jul/1994](graficos/valor_real_mensal.png)

Em julho de 1994, primeiro mês do real, o salário mínimo era R$ 64,79. Trinta e dois anos e 741% de IPCA depois, ele é R$ 1.621,00. O valor em reais subiu 25,0 vezes; descontada a inflação, o poder de compra quase triplicou. A subida, porém, foi desigual de uma década para outra, e dentro de cada ano o salário escorrega mês a mês até o próximo reajuste.

## Três décadas de reajustes

| Reajustes de | Ganho real acumulado (INPC) |
|---|---:|
| 1995 a 2004 | +48% |
| 2005 a 2014 | +68% |
| 2015 a 2024 | +10% |

O maior ganho foi em 1995: aumento de 42,9% contra INPC de 16,5%, ou +22,6% real. O pior ano foi 1996, com -5,3%. Os anos de perda foram 1994, 1996, 1997, 2011, 2017 e 2018. Em 2020, 2021 e 2022 o reajuste só repôs a inflação.

Desde 2023 todo ano teve ganho real. Nos três últimos: 2024 teve +5,6% (aumento de 7,0% contra INPC de 1,3% em 8 meses), 2025 teve +2,6% e 2026, +2,8%.

## O serrote

O salário fica parado em reais de janeiro a dezembro, e a inflação não para. Por isso a linha do gráfico acima tem cara de serrote: sobe no reajuste e desce até o seguinte.

Nos 22 ciclos de 12 meses que começaram com os reajustes de 1995 a 2025, o último mês antes do reajuste valia em média 5,8% menos que o primeiro (pelo IPCA), cerca de R$ 94 sobre o salário de hoje. O pior ciclo foi o de 1995, com 13,8%. Olhando só os 13 ciclos de janeiro a dezembro, de 2010 a 2025, a perda média foi de 5,0%, entre 2,5% e 8,9% conforme o ano. No ciclo atual, de jan/2026 a out/2026, a perda já chegou a 3,6%.

Treze anos é pouco para uma média firme, então calculei um intervalo. Sorteei 10.000 vezes, com reposição, conjuntos de 13 ciclos a partir dos 13 observados (bootstrap) e guardei a média de cada sorteio: 95% delas ficaram entre 4,1% e 6,0%, ou de R$ 67 a R$ 98 sobre o salário de hoje. O bootstrap trata cada ano como independente do vizinho, o que pode não valer aqui, e por isso leio esse intervalo como uma estimativa otimista: o verdadeiro deve ser mais largo.

A conta está em [`sql/05_perda_entre_reajustes.sql`](sql/05_perda_entre_reajustes.sql). A CTE `ciclos` usa a janela `LEAD()` para achar, em cada reajuste, o mês do reajuste seguinte; a CTE `limites` fecha cada ciclo no mês anterior a ele:

```sql
WITH ciclos AS (
    SELECT
        mes                                     AS inicio,
        valor_novo                              AS valor,
        LEAD(mes) OVER (ORDER BY mes)           AS proximo_reajuste
    FROM reajustes
),
limites AS (
    SELECT
        c.inicio,
        c.valor,
        COALESCE(
            (SELECT MAX(b.mes) FROM base b WHERE b.mes < c.proximo_reajuste),
            (SELECT MAX(mes) FROM base)
        )                                       AS fim,
        c.proximo_reajuste IS NULL              AS em_curso
    FROM ciclos c
)
SELECT
    l.inicio,
    l.fim,
    l.valor,
    l.em_curso,
    ROUND(i.salario_real, 2)                                AS real_inicio,
    ROUND(f.salario_real, 2)                                AS real_fim,
    ROUND(100.0 * (f.salario_real / i.salario_real - 1), 2) AS perda_real_pct
FROM limites l
JOIN base i ON i.mes = l.inicio
JOIN base f ON f.mes = l.fim
ORDER BY l.inicio;
```

A `base` e a lista de `reajustes` vêm de [`sql/00_views.sql`](sql/00_views.sql), que acumula a inflação com `EXP(SUM(LN(1 + ipca / 100.0)) OVER (ORDER BY mes))` e acha os meses de reajuste com `LAG`. São 8 arquivos de SQL ao todo, rodados pelo `analise.py` num banco SQLite.

## A década fraca pode ter sido sorte?

Na média por ano, o ganho real caiu de 5,4% em 2005-2014 para 1,0% em 2015-2024, uma diferença de 4,4 pontos. Com só 10 anos de cada lado, quis saber se uma queda dessas aparece facilmente por acaso.

Usei um teste de permutação com numpy: embaralhei os 20 anos entre as duas décadas 100.000 vezes, como se a década não importasse, e contei quantas vezes a diferença saiu igual ou maior que a real. Foram 0,26% das vezes (p unilateral = 0,0026). Contando diferenças grandes para qualquer lado, o p bilateral é 0,0052.

Na primeira versão eu mostrava só o p unilateral e dizia apenas que, com 10 anos de cada lado, o teste não explicava a causa. Na revisão acrescentei o bilateral e dois avisos que deixam o resultado menos forte do que parece. Escolhi as duas décadas depois de olhar a série, o que favorece achar diferença. E anos vizinhos não são independentes (a mesma regra de reajuste vale por vários anos seguidos), enquanto o teste supõe que são. Com isso o p-valor verdadeiro é maior que o calculado. O teste indica que a queda dificilmente é acaso e não diz o motivo: regra de reajuste, PIB fraco e inflação ficam todos em aberto.

## Quem sente isso no bolso

Esta é uma análise de dados históricos, sem recomendação de investimento.

Para quem monta o orçamento da casa a partir do salário mínimo, o valor de janeiro não é o de dezembro. Nos ciclos de 2010 a 2025, o fim do ano chegou em média com 5,0% menos poder de compra. Na hora de planejar os gastos fixos, ajuda contar com o poder de compra do fim do ano.

Para empresas com folha, benefício ou contrato atrelado ao mínimo, o reajuste sai em janeiro e, nos últimos 3 anos, ficou entre 6,8% e 7,5%. Pela [Lei 14.663/2023](https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/lei/l14663.htm), art. 3º, ele soma o INPC dos 12 meses até novembro e o crescimento real do PIB de dois anos antes (se o PIB cair, fica só o INPC). A [Lei 15.077/2024](https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2024/lei/L15077.htm), art. 4º, põe piso e teto nesse ganho real de 2025 a 2030, ligados ao limite de despesas do arcabouço fiscal (Lei Complementar 200/2023). Como o PIB de dois anos antes já é conhecido bem antes de janeiro, dá para estimar o custo do ano seguinte assim que sai o INPC de novembro, respeitando o piso e o teto.

Antes de 2024 houve outras regras e reajustes em outros meses (abril, maio, março, fevereiro). O projeto descreve os números por ano e não compara regras nem governos.

## Escolhas que mudam o número

O ponto de partida pesa. Jul/1994 foi o mês da troca de moeda, e os R$ 64,79 vinham da conversão da URV; em set/1994 o salário já era R$ 70,00. Por isso calculo também desde jan/2000: R$ 136,00 na época (R$ 655,72 em preços de out/2026), ganho real de 147% até out/2026 (2,47 vezes), com IPCA de 382%.

Uso dois índices para duas perguntas. O ganho acumulado e o salário "em reais de hoje" usam o IPCA, a inflação oficial. A comparação de cada reajuste usa o INPC, índice da regra de reajuste, que mede a inflação das famílias com renda de 1 a 5 salários mínimos. A tabela de reajustes do painel mostra os dois.

A inflação de cada reajuste é a dos meses em que o valor antigo valeu, do mês em que ele começou ao mês anterior ao reajuste. A lei, desde 2024, usa o INPC de dezembro a novembro, um mês antes. Preferi a janela própria para comparar do mesmo jeito reajustes feitos em meses diferentes; para 2025, ela dá INPC de 4,8%.

Em 2011, 2020 e 2023 houve dois reajustes no ano, e o resultado do ano junta os dois. Como a inflação de cada reajuste começa no anterior, 2024 compara o aumento com o INPC de mai a dez/2023 (8 meses), porque o reajuste de mai/2023 já tinha coberto janeiro a abril.

Ganhos reais entre -0,05% e +0,05% contam como "só repôs a inflação", porque o valor do salário é arredondado em reais inteiros. O salário de cada mês é corrigido pelo índice do fim daquele mês. E dois anos estão incompletos: 1994 vai de julho a dezembro e 2026, de janeiro a outubro.

## O texto que o script escreve

O bloco abaixo é reescrito pelo `analise.py` a cada execução, com os mesmos números de `resultados/numeros.json` e `resultados/conclusoes.md`:

<!-- CONCLUSOES:INICIO -->
1. Poder de compra: o salário mínimo de jul/1994 era R$ 64,79, que em preços de out/2026 (corrigido pelo IPCA) equivalem a R$ 545,15. Em out/2026 ele é R$ 1.621,00. Descontada a inflação, o ganho real foi de 197%: o salário de hoje compra 2,97 vezes o que comprava no início do real. No mesmo período o IPCA acumulou 741% e o valor nominal subiu 25,0 vezes.
2. Desde jan/2000: o salário era R$ 136,00 (R$ 655,72 em preços de out/2026). O ganho real até out/2026 foi de 147% (2,47 vezes), com IPCA acumulado de 382%.
3. Ano a ano, contra o INPC dos meses em que o valor antigo valeu: de 1994 a 2026 foram 36 reajustes em 33 anos. 24 anos tiveram ganho real, 6 tiveram perda (1994, 1996, 1997, 2011, 2017, 2018) e 3 só repuseram a inflação (2020, 2021, 2022). O maior ganho foi em 1995 (+22,6%: aumento de 42,9% contra INPC de 16,5%); o pior resultado foi em 1996 (-5,3%).
4. Por décadas de reajustes, o ganho real acumulado foi de +48% em 1995-2004, +68% em 2005-2014 e +10% em 2015-2024. Últimos anos: 2024: +5,6% (aumento de 7,0% contra INPC de 1,3% em 8 meses); 2025: +2,6% (aumento de 7,5% contra INPC de 4,8% em 12 meses); 2026: +2,8% (aumento de 6,8% contra INPC de 3,9% em 12 meses).
5. Entre um reajuste e outro o salário perde poder de compra mês a mês. Nos 22 ciclos de 12 meses (os que começaram com os reajustes de 1995 a 2025), o valor real no último mês antes do reajuste ficou, em média, 5,8% abaixo do valor do primeiro mês (pelo IPCA). Sobre o salário de hoje, isso dá cerca de R$ 94 a menos por mês no fim do ciclo. A maior perda foi no ciclo de 1995 (13,8%). Só nos 13 ciclos de janeiro a dezembro (de 2010 a 2025), a perda média foi de 5,0% (cerca de R$ 81 sobre o salário de hoje), variando de 2,5% a 8,9%. No ciclo atual, de jan/2026 a out/2026, a perda já é de 3,6%.
6. Intervalo da perda dentro do ano: reamostrando os 13 ciclos de janeiro a dezembro 10.000 vezes (bootstrap), o intervalo de 95% da perda média vai de 4,1% a 6,0% (R$ 67 a R$ 98 sobre o salário de hoje). Com só 13 anos, e anos vizinhos que podem não ser independentes, esse intervalo é aproximado e pode estar estreito demais.
7. Em reais de out/2026, o salário mínimo médio de 1995 valia R$ 605 (37% do valor de hoje) e o de 2000 valia R$ 693 (43% do valor de hoje).
8. Teste estatístico: o ganho real médio por ano caiu de 5,4% em 2005-2014 para 1,0% em 2015-2024 (diferença de 4,4 pontos). Num teste de permutação, que embaralha os 20 anos entre as duas décadas 100.000 vezes, uma diferença desse tamanho ou maior só apareceu por acaso em 0,26% das vezes (p unilateral = 0,0026; bilateral = 0,0052). As décadas foram escolhidas olhando a série e anos vizinhos não são independentes, então o p-valor é otimista; o teste indica que a queda dificilmente é acaso, mas não diz a causa.
<!-- CONCLUSOES:FIM -->

![Ganho real de cada ano de reajuste](graficos/ganho_real_por_ano.png)

![Perda de poder de compra entre reajustes](graficos/perda_entre_reajustes.png)

## Próximas apurações

O serrote hoje é medido só pelo IPCA. Quero refazer a conta pelo INPC, o índice das famílias que ganham de 1 a 5 salários mínimos, e ver se a perda dentro do ano muda.

Para o intervalo da perda, o passo seguinte é um bootstrap em blocos de anos vizinhos, que não supõe independência entre um ano e o outro.

Também quero cruzar o salário com o custo da cesta básica por capital, o que exige outra fonte e outra checagem de licença antes de entrar no projeto.

## Séries e licença

Banco Central do Brasil, Sistema Gerenciador de Séries Temporais (SGS), pela API `https://api.bcb.gov.br/dados/serie/bcdata.sgs.<código>/dados?formato=json`: série 1619 (salário mínimo, valor mensal em reais), 433 (IPCA, variação mensal) e 188 (INPC, variação mensal). O IPCA e o INPC são calculados pelo IBGE e republicados no SGS. A base vai de jul/1994 a out/2026, último mês com IPCA e INPC publicados quando baixei os dados (dez/2026): 388 meses e 36 mudanças de valor. O salário de nov e dez/2026 já está na série, mas fica fora das contas porque ainda não há inflação desses meses.

No [Portal de Dados Abertos do Banco Central](https://dadosabertos.bcb.gov.br), as séries do SGS são publicadas com a licença Open Data Commons Open Database License (ODbL) (exemplo: [IPCA, serviços, série 10844](https://dadosabertos.bcb.gov.br/dataset/10844-indice-de-precos-ao-consumidor-amplo-ipca---servicos)). As três séries usadas aqui não têm página própria no portal (conferido pela busca do portal em dez/2026); para elas valem os [Termos de Uso do BC](https://www.bcb.gov.br/acessoinformacao/politicaprivacidade), que permitem "a reprodução total ou parcial do conteúdo do site e dos serviços digitais do BC, preservada a integridade das informações e citada a fonte". O IPCA e o INPC vêm do IBGE, órgão federal: o [Decreto 8.777/2016](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2016/decreto/d8777.htm) garante livre reuso dos dados abertos federais, citando a fonte.

O código deste repositório está sob a licença MIT ([LICENSE](LICENSE)). Os arquivos de `resultados/` são derivados dessas séries e mantêm a atribuição e as licenças das fontes acima.

## Para rodar

```
python -m pip install pandas matplotlib requests
python -I analise.py
```

Precisa de Python 3.9 ou mais novo. O script baixa as três séries para `dados/` se a pasta estiver vazia (apague a pasta para baixar de novo), confere meses faltando, repetidos e vazios, e gera `resultados/`, `graficos/` e o `painel.html` a partir de `painel_modelo.html`. O painel é HTML, CSS e JavaScript, com gráficos em SVG sem biblioteca. Se o `-I` reclamar de pandas, rode sem ele.
