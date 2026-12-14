# Brazil's minimum wage buys 2.97 times what it did in 1994, yet loses about 5% of its value between January and December

[Português](README.md) | English

From July 1994, the first month of the Real, to October 2026, the minimum wage went from R$ 64.79 to R$ 1,621.00. Prices measured by IPCA, the official inflation index, rose 741% over the same period, so the real gain is 197%: today's wage buys 2.97 times what the 1994 one did.

Inside each year the picture is less comfortable. The wage stays fixed in reais until the next adjustment while prices keep rising. In the 13 January to December cycles from 2010 to 2025, the wage reached December worth 5.0% less on average than in January, about R$ 81 a month at today's value. A bootstrap over those 13 years puts the 95% interval for that average between 4.1% and 6.0%.

The [dashboard](https://carvalhoo3.github.io/salario-minimo-poder-de-compra/painel.html) (in Portuguese) lets you choose the starting year and switch between IPCA and INPC.

![Minimum wage adjusted by IPCA since Jul/1994](graficos/valor_real_mensal.png)

## Where the numbers come from

Three monthly series from the Banco Central do Brasil SGS API: 1619 (minimum wage), 433 (IPCA) and 188 (INPC). IPCA and INPC are produced by IBGE. The analysis covers Jul/1994 to Oct/2026, 388 months and 36 changes in the wage.

`analise.py` loads the series into SQLite and runs eight SQL files. The core of the saw-tooth measure is in [`sql/05_perda_entre_reajustes.sql`](sql/05_perda_entre_reajustes.sql):

```sql
WITH ciclos AS (
    SELECT mes AS inicio, valor_novo AS valor,
           LEAD(mes) OVER (ORDER BY mes) AS proximo_reajuste
    FROM reajustes
), ...
```

`LEAD()` finds, for each adjustment, the month of the next one, which closes the cycle. Cumulative inflation in [`sql/00_views.sql`](sql/00_views.sql) is a running product written as `EXP(SUM(LN(1 + ipca / 100.0)) OVER (ORDER BY mes))`, and adjustments are detected with `LAG()`.

## Three decades, three speeds

Summing the real gain of each year's adjustment against INPC: +48% from 1995 to 2004, +68% from 2005 to 2014 and +10% from 2015 to 2024. 24 of the 33 years had a real gain, 6 had a loss and 3 only matched inflation. The best year was 1995 (+22.6%), the worst 1996 (-5.3%).

I wanted to know whether the slowdown between the last two decades could be chance. The average yearly gain fell from 5.4% to 1.0%. A permutation test with numpy (100,000 shuffles of the 20 years, fixed seed) gives one-sided p = 0.0026 and two-sided p = 0.0052. Two caveats make that weaker than it looks: I picked the decades after seeing the series, and neighbouring years are not independent. The test suggests the drop is unlikely to be chance and says nothing about why it happened.

## Decisions I made

I measure the long-run gain with IPCA and each adjustment with INPC, the index named in the adjustment rule, over the months the old value was in force. The law since 2024 uses December to November; I kept my own window so adjustments made in different months compare the same way.

Jul/1994 was the changeover month and the wage was already R$ 70.00 by Sep/1994, so I also report the gain from Jan/2000: 147% (2.47 times).

Real gains between -0.05% and +0.05% count as "inflation only", because the wage is rounded to whole reais. 1994 (from July) and 2026 (to October) are partial years.

## What I would do next

Measure the saw-tooth with INPC as well, replace the simple bootstrap with a block bootstrap that does not assume independent years, and compare the wage with the cost of a basic food basket, which needs another source and another license check.

## Data and license

Banco Central do Brasil, SGS. SGS series are published on the [BCB Open Data Portal](https://dadosabertos.bcb.gov.br) under the Open Data Commons Open Database License (ODbL), and the [BCB Terms of Use](https://www.bcb.gov.br/acessoinformacao/politicaprivacidade) allow reproduction with attribution. IBGE indices are open federal data under [Decree 8,777/2016](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2016/decreto/d8777.htm). The code is MIT licensed ([LICENSE](LICENSE)); the files in `resultados/` are derived from these series and keep their attribution.

```
python -m pip install pandas matplotlib requests
python -I analise.py
```

Historical data analysis only, with no investment advice.
