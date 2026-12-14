-- Pergunta: para quem olha a partir de um ano qualquer (1994, 2000, 2010...),
-- quanto o salário do último mês da série ganhou de poder de compra?
-- O ponto de partida de cada ano é o primeiro mês do ano na série
-- (jul/1994 para 1994, janeiro nos outros). Ganho real = salário de hoje
-- dividido pelo salário de partida levado aos preços de hoje, pelo IPCA
-- e pelo INPC. Usado no controle "ano de partida" do painel.
WITH partida AS (
    SELECT
        ano,
        mes,
        salario,
        idx_ipca,
        idx_inpc,
        ROW_NUMBER() OVER (PARTITION BY ano ORDER BY mes) AS ordem
    FROM base
),
ultimo AS (
    SELECT mes, salario, idx_ipca, idx_inpc
    FROM base
    ORDER BY mes DESC
    LIMIT 1
)
SELECT
    p.ano,
    p.mes                                                           AS mes_partida,
    p.salario                                                       AS salario_partida,
    ROUND(p.salario * u.idx_ipca / p.idx_ipca, 2)                   AS partida_real_ipca,
    ROUND(p.salario * u.idx_inpc / p.idx_inpc, 2)                   AS partida_real_inpc,
    ROUND(100.0 * (u.idx_ipca / p.idx_ipca - 1), 1)                 AS ipca_acum_pct,
    ROUND(100.0 * (u.idx_inpc / p.idx_inpc - 1), 1)                 AS inpc_acum_pct,
    ROUND(u.salario / (p.salario * u.idx_ipca / p.idx_ipca), 2)     AS vezes_real_ipca,
    ROUND(u.salario / (p.salario * u.idx_inpc / p.idx_inpc), 2)     AS vezes_real_inpc,
    ROUND(100.0 * (u.salario / (p.salario * u.idx_ipca / p.idx_ipca) - 1), 1) AS ganho_real_ipca_pct,
    ROUND(100.0 * (u.salario / (p.salario * u.idx_inpc / p.idx_inpc) - 1), 1) AS ganho_real_inpc_pct
FROM partida p
CROSS JOIN ultimo u
WHERE p.ordem = 1
ORDER BY p.ano;
