-- Pergunta: quanto o salário mínimo ganhou de poder de compra desde o
-- início do real (jul/1994) e desde jan/2000, descontando o IPCA?
-- Ganho real = (valor de hoje / valor de antes) / (inflação acumulada) - 1.
-- Como o salário_real já está em reais do último mês, basta dividir.
WITH pontos AS (
    SELECT
        (SELECT MIN(mes) FROM base)                    AS mes_inicio,
        '2000-01'                                      AS mes_2000,
        (SELECT MAX(mes) FROM base)                    AS mes_fim
)
SELECT
    p.mes_inicio,
    i.salario                                          AS salario_inicio,
    ROUND(i.salario_real, 2)                           AS salario_inicio_real,
    p.mes_2000,
    d.salario                                          AS salario_2000,
    ROUND(d.salario_real, 2)                           AS salario_2000_real,
    p.mes_fim,
    f.salario                                          AS salario_fim,
    -- inflação acumulada pelo IPCA entre o mês de partida e o último mês
    ROUND(100.0 * (f.idx_ipca / i.idx_ipca - 1), 1)    AS ipca_acum_desde_inicio_pct,
    ROUND(100.0 * (f.idx_ipca / d.idx_ipca - 1), 1)    AS ipca_acum_desde_2000_pct,
    ROUND(f.salario / i.salario, 2)                    AS vezes_nominal_desde_inicio,
    ROUND(100.0 * (f.salario_real / i.salario_real - 1), 1) AS ganho_real_desde_inicio_pct,
    ROUND(f.salario_real / i.salario_real, 2)          AS vezes_real_desde_inicio,
    ROUND(100.0 * (f.salario_real / d.salario_real - 1), 1) AS ganho_real_desde_2000_pct,
    ROUND(f.salario_real / d.salario_real, 2)          AS vezes_real_desde_2000
FROM pontos p
JOIN base i ON i.mes = p.mes_inicio
JOIN base d ON d.mes = p.mes_2000
JOIN base f ON f.mes = p.mes_fim;
