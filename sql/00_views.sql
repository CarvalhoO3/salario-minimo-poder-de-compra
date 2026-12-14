-- Views de apoio usadas pelas outras consultas.
-- Tabela de origem: serie(mes 'AAAA-MM', salario, ipca, inpc), uma linha por mês,
-- de jul/1994 (início do real) ao último mês com IPCA e INPC publicados.
-- ipca e inpc são a variação do mês em %.

DROP VIEW IF EXISTS base;
DROP VIEW IF EXISTS reajustes;

-- base: índices acumulados e salário em reais do último mês da série.
-- Índice acumulado = produto de (1 + variação/100) desde jul/1994,
-- calculado como EXP(SUM(LN(...))) numa janela que cresce mês a mês.
-- O índice "no fim do mês" já inclui a inflação daquele mês; o índice
-- "antes" é o do fim do mês anterior (útil para somar janelas de meses).
CREATE VIEW base AS
WITH acumulado AS (
    SELECT
        mes,
        salario,
        ipca,
        inpc,
        EXP(SUM(LN(1 + ipca / 100.0)) OVER (ORDER BY mes)) AS idx_ipca,
        EXP(SUM(LN(1 + inpc / 100.0)) OVER (ORDER BY mes)) AS idx_inpc
    FROM serie
)
SELECT
    mes,
    CAST(SUBSTR(mes, 1, 4) AS INTEGER)                      AS ano,
    salario,
    ipca,
    inpc,
    idx_ipca,
    idx_inpc,
    idx_ipca / (1 + ipca / 100.0)                           AS idx_ipca_antes,
    idx_inpc / (1 + inpc / 100.0)                           AS idx_inpc_antes,
    -- salário do mês levado aos preços do último mês da série (pelo IPCA)
    salario * (SELECT idx_ipca FROM acumulado ORDER BY mes DESC LIMIT 1) / idx_ipca
                                                            AS salario_real
FROM acumulado;

-- reajustes: cada mês em que o valor do salário mínimo mudou.
-- mes_anterior = mês em que o valor antigo passou a valer (reajuste anterior
-- ou jul/1994, o primeiro mês da série).
CREATE VIEW reajustes AS
WITH mudancas AS (
    SELECT
        mes,
        ano,
        salario,
        LAG(salario) OVER (ORDER BY mes) AS salario_antes
    FROM base
),
eventos AS (
    SELECT mes, ano, salario, salario_antes
    FROM mudancas
    WHERE salario_antes IS NULL OR salario <> salario_antes
)
SELECT
    mes,
    ano,
    salario_antes                                   AS valor_antigo,
    salario                                         AS valor_novo,
    LAG(mes) OVER (ORDER BY mes)                    AS mes_anterior
FROM eventos;
