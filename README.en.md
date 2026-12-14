# Brazil's minimum wage buys 2.97 times what it did in 1994, and lost 5% on average from January to December (2010 to 2025)

[Português](README.md) | English

| Since the Real was launched | |
|---|---:|
| Minimum wage in Oct/2026 | R$ 1,621.00 |
| Real gain over Jul/1994, using IPCA (official inflation) | 197% (2.97 times) |
| Years with a real gain, a loss, or inflation only (1994 to 2026) | 24, 6 and 3 |
| Average loss from January to December (2010 to 2025) | 5.0% |

The [dashboard](https://carvalhoo3.github.io/salario-minimo-poder-de-compra/painel.html) (in Portuguese) lets you pick the starting year and switch between IPCA and INPC.

![Minimum wage adjusted by IPCA since Jul/1994](graficos/valor_real_mensal.png)

## Three decades

Summed real gains by decade of adjustments: +48% (1995-2004), +68% (2005-2014) and +10% (2015-2024). The best year was 1995 (+22.6%), the worst 1996 (-5.3%).

## The saw-tooth

The wage is fixed in reais for twelve months while prices keep rising. Across the 22 twelve-month cycles from 1995 to 2025, the last month before a raise was worth 5.8% less on average than the first. [`sql/05_perda_entre_reajustes.sql`](sql/05_perda_entre_reajustes.sql) finds each cycle with a CTE and the `LEAD()` window function; cumulative inflation in [`sql/00_views.sql`](sql/00_views.sql) uses `EXP(SUM(LN(1 + x)) OVER (ORDER BY mes))`.

## Was the weak decade just luck?

The average yearly real gain fell from 5.4% (2005-2014) to 1.0% (2015-2024). A permutation test with numpy (100,000 shuffles, fixed seed) gives one-sided p = 0.0026 and two-sided p = 0.0052. In a review I added the two-sided value and two caveats: I chose the decades after looking at the series, and neighbouring years are not independent, so the real p-value is larger. The test says the drop is unlikely to be chance; it says nothing about the cause.

## Choices that move the numbers

- Jul/1994 was the currency changeover month; the wage was already R$ 70.00 by Sep/1994, so the project also measures from Jan/2000 (real gain of 147%).
- Accumulated gains use IPCA; each adjustment is compared with INPC, the index in the adjustment rule, over the months the old value was in force.
- 1994 (from July) and 2026 (to October) are incomplete years.

## Data and license

Banco Central do Brasil, SGS API: series 1619 (minimum wage), 433 (IPCA) and 188 (INPC); IPCA and INPC are produced by IBGE. SGS series are published on the [BCB Open Data Portal](https://dadosabertos.bcb.gov.br) under the Open Data Commons Open Database License (ODbL); the [BCB Terms of Use](https://www.bcb.gov.br/acessoinformacao/politicaprivacidade) allow reproduction with attribution; IBGE data are open federal data under [Decree 8,777/2016](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2016/decreto/d8777.htm). Period: Jul/1994 to Oct/2026.

## Run it

```
python -m pip install pandas matplotlib requests
python -I analise.py
```

Historical data analysis only, with no investment advice.
