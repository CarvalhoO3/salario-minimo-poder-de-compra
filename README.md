# Poder de compra do salário mínimo desde o início do real

Português | [English](README.en.md)

**Pergunta:** descontada a inflação, quanto o salário mínimo ganhou de poder de compra desde julho de 1994, e o que aconteceu em cada reajuste?

## Resultado em 30 segundos

- Em out/2026 o salário mínimo (R$ 1.621,00) compra **2,97 vezes** o que comprava em jul/1994: ganho real de 197% pelo IPCA.
- De 1994 a 2026 foram 24 anos com ganho real, 6 com perda e 3 que só repuseram a inflação. O ganho médio por ano caiu de 5,4% (2005-2014) para 1,0% (2015-2024), diferença que um teste de permutação aponta como difícil de ser acaso (p = 0,0026 unilateral, 0,0052 bilateral).
- Dentro do ano o valor fica parado e a inflação segue: de 2010 a 2025 o salário chegou a dezembro valendo em média 5,0% menos do que em janeiro.

**[Ver o painel](https://carvalhoo3.github.io/salario-minimo-poder-de-compra/painel.html)**

![Salário mínimo corrigido pelo IPCA desde jul/1994](graficos/valor_real_mensal.png)

## O que fazer com isso

Análise de dados históricos. Não é recomendação de investimento.

- Para quem organiza o orçamento da casa com base no salário mínimo: o valor é o mesmo de janeiro a dezembro, mas o poder de compra cai mês a mês. Nos 13 ciclos de janeiro a dezembro desde 2010, o salário chegou ao fim do ano valendo em média 5,0% menos do que no começo (cerca de R$ 81 por mês sobre o valor de hoje). Na hora de planejar os gastos fixos, ajuda contar com o poder de compra do fim do ano.
- Para empresas com folha, benefícios ou contratos ligados ao salário mínimo: o reajuste sai em janeiro e, nos últimos 3 anos, ficou entre 6,8% e 7,5%. A regra atual soma o INPC de 12 meses até novembro com o crescimento do PIB de dois anos antes, com limites para o ganho real de 2025 a 2030 (veja "Regra de reajuste" abaixo). O crescimento do PIB de dois anos antes já é conhecido bem antes do reajuste; com ele e o INPC de novembro, dá para estimar o custo do ano seguinte, respeitando o piso e o teto do ganho real.

## Perguntas

1. Quanto o salário mínimo ganhou de poder de compra desde jul/1994 e desde jan/2000, descontado o IPCA?
2. Cada reajuste repôs a inflação (INPC) do período? Quanto deu de ganho real?
3. Em quais anos houve ganho, perda ou só reposição?
4. Quanto o salário perde entre um reajuste e o próximo?
5. Quanto valia o salário mínimo de cada ano em reais de hoje?

## Conclusões

Números gerados pelo `analise.py` (também em `resultados/conclusoes.md` e `resultados/numeros.json`):

<!-- CONCLUSOES:INICIO -->
1. Poder de compra: o salário mínimo de jul/1994 era R$ 64,79, que em preços de out/2026 (corrigido pelo IPCA) equivalem a R$ 545,15. Em out/2026 ele é R$ 1.621,00. Descontada a inflação, o ganho real foi de 197%: o salário de hoje compra 2,97 vezes o que comprava no início do real. No mesmo período o IPCA acumulou 741% e o valor nominal subiu 25,0 vezes.
2. Desde jan/2000: o salário era R$ 136,00 (R$ 655,72 em preços de out/2026). O ganho real até out/2026 foi de 147% (2,47 vezes), com IPCA acumulado de 382%.
3. Ano a ano, contra o INPC dos meses em que o valor antigo valeu: de 1994 a 2026 foram 36 reajustes em 33 anos. 24 anos tiveram ganho real, 6 tiveram perda (1994, 1996, 1997, 2011, 2017, 2018) e 3 só repuseram a inflação (2020, 2021, 2022). O maior ganho foi em 1995 (+22,6%: aumento de 42,9% contra INPC de 16,5%); o pior resultado foi em 1996 (-5,3%).
4. Por décadas de reajustes, o ganho real somado foi de +48% em 1995-2004, +68% em 2005-2014 e +10% em 2015-2024. Últimos anos: 2024: +5,6% (aumento de 7,0% contra INPC de 1,3% em 8 meses); 2025: +2,6% (aumento de 7,5% contra INPC de 4,8% em 12 meses); 2026: +2,8% (aumento de 6,8% contra INPC de 3,9% em 12 meses).
5. Entre um reajuste e outro o salário perde poder de compra mês a mês. Nos 22 ciclos de 12 meses (os que começaram com os reajustes de 1995 a 2025), o valor real no último mês antes do reajuste ficou, em média, 5,8% abaixo do valor do primeiro mês (pelo IPCA). Sobre o salário de hoje, isso dá cerca de R$ 94 a menos por mês no fim do ciclo. A maior perda foi no ciclo de 1995 (13,8%). Só nos 13 ciclos de janeiro a dezembro (de 2010 a 2025), a perda média foi de 5,0% (cerca de R$ 81 sobre o salário de hoje), variando de 2,5% a 8,9%. No ciclo atual, de jan/2026 a out/2026, a perda já é de 3,6%.
6. Em reais de out/2026, o salário mínimo médio de 1995 valia R$ 605 (37% do valor de hoje) e o de 2000 valia R$ 693 (43% do valor de hoje).
7. Teste estatístico: o ganho real médio por ano caiu de 5,4% em 2005-2014 para 1,0% em 2015-2024 (diferença de 4,4 pontos). Num teste de permutação, que embaralha os 20 anos entre as duas décadas 100.000 vezes, uma diferença desse tamanho ou maior só apareceu por acaso em 0,26% das vezes (p unilateral = 0,0026; bilateral = 0,0052). As décadas foram escolhidas olhando a série e anos vizinhos não são independentes, então o p-valor é otimista; o teste indica que a queda dificilmente é acaso, mas não diz a causa.
<!-- CONCLUSOES:FIM -->

![Ganho real de cada ano de reajuste](graficos/ganho_real_por_ano.png)

![Perda de poder de compra entre reajustes](graficos/perda_entre_reajustes.png)

## Dados

- **Fonte:** Banco Central do Brasil, Sistema Gerenciador de Séries Temporais (SGS), pela API `https://api.bcb.gov.br/dados/serie/bcdata.sgs.<código>/dados?formato=json`:
  - 1619: salário mínimo (valor mensal em reais);
  - 433: IPCA, variação mensal (%);
  - 188: INPC, variação mensal (%).
  O IPCA e o INPC são calculados pelo IBGE; o SGS republica as séries.
- **Licença:** no [Portal de Dados Abertos do Banco Central](https://dadosabertos.bcb.gov.br), as séries do SGS são publicadas com a licença Open Data Commons Open Database License (ODbL) (exemplo: [IPCA, serviços, série 10844](https://dadosabertos.bcb.gov.br/dataset/10844-indice-de-precos-ao-consumidor-amplo-ipca---servicos)). As três séries usadas aqui não têm página própria no portal (conferido pela busca do portal em dez/2026); para elas valem os [Termos de Uso do BC](https://www.bcb.gov.br/acessoinformacao/politicaprivacidade), que permitem "a reprodução total ou parcial do conteúdo do site e dos serviços digitais do BC, preservada a integridade das informações e citada a fonte". O IPCA e o INPC vêm do IBGE, órgão federal: o [Decreto 8.777/2016](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2016/decreto/d8777.htm) garante livre reuso dos dados abertos federais, citando a fonte.
- **Período:** jul/1994 (primeiro mês do real) a out/2026 (último mês com IPCA e INPC publicados quando os dados foram baixados, dez/2026). O salário de nov e dez/2026 já está na série, mas fica fora das contas porque ainda não há inflação desses meses.
- **Filtros:** nenhum além do período. A base tem 388 meses e 36 mudanças de valor do salário mínimo.

As séries baixadas não vão para o repositório; o script baixa de novo se a pasta `dados/` estiver vazia.

## Regra de reajuste

Pela [Lei 14.663/2023](https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/lei/l14663.htm), art. 3º, o reajuste de 1º de janeiro soma:

- a variação do INPC nos 12 meses encerrados em novembro do ano anterior (repõe a inflação);
- a taxa de crescimento real do PIB de dois anos antes (ganho real). Se o PIB cair, o reajuste é só o INPC.

A [Lei 15.077/2024](https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2024/lei/L15077.htm), art. 4º, limita esse aumento real entre 2025 e 2030 a um piso e a um teto ligados ao limite de despesas do arcabouço fiscal (Lei Complementar 200/2023). Antes de 2024 houve outras regras e reajustes em meses diferentes (abril, maio, março, fevereiro); este projeto descreve os números por ano, sem comparar regras nem atribuir resultados a governos.

## O que foi feito

1. **Download e conferência:** o `analise.py` baixa as três séries, confere meses faltando, repetidos e vazios, e mostra na tela as faixas de valores antes das contas.
2. **Banco SQLite:** uma tabela `serie` com uma linha por mês (salário, IPCA, INPC).
3. **7 consultas SQL comentadas** na pasta [`sql/`](sql/), além das views de apoio:
   - `00_views.sql`: índices de inflação acumulados, salário em reais de out/2026 e a lista de reajustes
   - `01_visao_geral.sql`: ganho real desde jul/1994 e desde jan/2000
   - `02_reajustes.sql`: cada reajuste contra o INPC e o IPCA do período
   - `03_por_ano.sql`: ganho ou perda real de cada ano
   - `04_valor_real_anual.sql`: o salário de cada ano em reais de hoje
   - `05_perda_entre_reajustes.sql`: quanto o salário perde entre um reajuste e o próximo
   - `06_mensal.sql`: série mês a mês para o gráfico e o painel, corrigida pelo IPCA e pelo INPC
   - `07_ganho_por_partida.sql`: ganho real até hoje para quem parte de cada ano (CTE com `ROW_NUMBER`), usado no controle do painel
4. **Estatística em Python:** teste de permutação com numpy comparando o ganho real médio de 2005-2014 e de 2015-2024 (veja a seção de estatística abaixo).
5. **Gráficos** em [`graficos/`](graficos/), com matplotlib.
6. **Resultados** em `resultados/`: um CSV por consulta, `numeros.json` (todos os números citados), `conclusoes.md` e `painel_dados.json` (dados organizados para o painel).
7. **Painel** em `painel.html`, gerado pelo script a partir de `painel_modelo.html` com os dados de `resultados/` embutidos: escolha do ano de partida com troca entre IPCA e INPC, gráficos interativos (o "serrote" mês a mês, o ganho de cada ano e a perda entre reajustes), tabela de reajustes ordenável e a seção "Como foi feito". Sem JavaScript, mostra os gráficos em PNG, os números e as tabelas.

## SQL em destaque

A inflação acumulada é o produto de (1 + variação do mês). Em SQL, o produto vira `EXP(SUM(LN(...)))` numa janela que cresce mês a mês; o salário de cada mês é levado aos preços do último mês dividindo pelos índices. A lista de reajustes usa `LAG` para achar os meses em que o valor mudou (arquivo [`sql/00_views.sql`](sql/00_views.sql)):

```sql
WITH acumulado AS (
    SELECT
        mes, salario, ipca, inpc,
        EXP(SUM(LN(1 + ipca / 100.0)) OVER (ORDER BY mes)) AS idx_ipca,
        EXP(SUM(LN(1 + inpc / 100.0)) OVER (ORDER BY mes)) AS idx_inpc
    FROM serie
)
SELECT
    mes,
    salario,
    salario * (SELECT idx_ipca FROM acumulado ORDER BY mes DESC LIMIT 1) / idx_ipca AS salario_real
FROM acumulado;

-- reajustes: meses em que o valor mudou
WITH mudancas AS (
    SELECT mes, salario, LAG(salario) OVER (ORDER BY mes) AS salario_antes
    FROM base
)
SELECT mes, salario_antes AS valor_antigo, salario AS valor_novo
FROM mudancas
WHERE salario_antes IS NULL OR salario <> salario_antes;
```

## Estatística: a queda do ganho real entre as décadas é acaso?

O ganho real somado foi de +68% em 2005-2014 e de +10% em 2015-2024. Para saber se essa diferença poderia ter saído por sorte, o `analise.py` faz um teste de permutação com os ganhos reais de cada ano (contra o INPC):

1. calcula a média de cada década: 5,4% ao ano em 2005-2014 e 1,0% em 2015-2024 (diferença de 4,4 pontos);
2. embaralha os 20 anos entre as duas décadas 100.000 vezes, como se a década não importasse, e mede a diferença a cada vez;
3. conta em quantas vezes a queda ficou igual ou maior que a real: 0,26% (p = 0,0026). Esse é o teste unilateral, que só pergunta se 2005-2014 foi maior. Contando diferenças grandes para qualquer lado (teste bilateral), p = 0,0052.

Em português simples: se a década não fizesse diferença, seria muito raro ver uma queda desse tamanho. Três cuidados:

- As duas décadas foram escolhidas depois de olhar a série, o que favorece achar diferença.
- Anos vizinhos não são independentes (a regra de reajuste vale por vários anos seguidos), e o teste supõe que são. Por isso o p-valor real é maior que o calculado.
- O teste não diz o motivo (regra de reajuste, PIB fraco, inflação). Com 10 anos de cada lado, ele indica só que a diferença dificilmente é sorte. Os números ficam em `resultados/numeros.json` (chaves `teste_*`).

## Cuidados nas contas

- **Ponto de partida.** Jul/1994 foi o mês de troca de moeda e o salário de R$ 64,79 vinha da conversão da URV; em set/1994 ele já foi para R$ 70,00. Por isso o projeto mostra também o ganho desde jan/2000.
- **Dois índices, dois usos.** O ganho acumulado e o salário "em reais de hoje" usam o IPCA, a inflação oficial. A comparação de cada reajuste usa o INPC, o índice da regra de reajuste, que mede a inflação das famílias com renda de 1 a 5 salários mínimos. A tabela de reajustes mostra os dois.
- **Janela da inflação de cada reajuste.** Aqui a inflação de cada reajuste é a dos meses em que o valor antigo valeu (do mês em que ele começou ao mês anterior ao reajuste). A regra legal desde 2024 usa o INPC de dezembro a novembro, um mês antes. A janela própria serve para comparar do mesmo jeito reajustes feitos em meses diferentes; para 2025, por exemplo, ela dá INPC de 4,8%.
- **Anos com dois reajustes.** Em 2011, 2020 e 2023 houve duas mudanças no ano; o resultado do ano junta as duas. Como a inflação de cada reajuste começa no reajuste anterior, 2024 compara o aumento com o INPC de mai a dez/2023 (8 meses), porque o reajuste de mai/2023 já tinha coberto jan a abr.
- **Reposição.** Ganhos reais entre -0,05% e +0,05% contam como "só repôs a inflação", porque o valor é arredondado para reais inteiros.
- **Mês de referência.** O salário de cada mês é corrigido pelo índice do fim daquele mês (já com a inflação do mês). O IPCA de 741% é a inflação do fim de jul/1994 ao fim de out/2026.
- **Ano incompleto.** 2026 vai só até outubro; 1994, de julho a dezembro.

## Como rodar

Precisa de Python 3.9 ou mais novo, com pandas, matplotlib e requests (o numpy vem junto com o pandas):

```
python -m pip install pandas matplotlib requests
```

Depois, dentro da pasta do projeto:

```
python -I analise.py
```

O script baixa as três séries para `dados/` (se ainda não estiverem lá), monta o banco, roda as consultas e gera `resultados/`, `graficos/` e `painel.html`. Para baixar tudo de novo, apague a pasta `dados/`. O `-I` faz o Python ignorar pacotes instalados só para o seu usuário; se aparecer "No module named pandas", instale num ambiente virtual ou rode sem o `-I`.

## Ferramentas

SQL (SQLite), Python, pandas, numpy, matplotlib, requests, HTML, CSS e JavaScript (gráficos em SVG, sem biblioteca).
