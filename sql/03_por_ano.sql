-- Pergunta: em quais anos o salário mínimo ganhou ou perdeu poder de compra?
-- Junta os reajustes de cada ano (há anos com dois: 2011, 2020 e 2023)
-- multiplicando os fatores. A inflação de cada reajuste é a dos meses em que
-- o valor antigo valeu, então os meses cobertos variam: em 2024, por exemplo,
-- são só mai a dez/2023, porque o reajuste de mai/2023 já cobriu jan a abr.
-- Ganho real do ano = produto dos fatores nominais / produto das inflações
-- de cada janela - 1.
-- Classificação pelo INPC (índice da regra de reajuste): "ganho" acima de
-- +0,05%, "perda" abaixo de -0,05% e "reposição" no meio (arredondamento).
WITH reaj AS (
    SELECT
        r.ano,
        (CAST(SUBSTR(r.mes, 1, 4) AS INTEGER) - CAST(SUBSTR(r.mes_anterior, 1, 4) AS INTEGER)) * 12
          + CAST(SUBSTR(r.mes, 6, 2) AS INTEGER) - CAST(SUBSTR(r.mes_anterior, 6, 2) AS INTEGER)
                                                  AS meses,
        r.valor_antigo,
        r.valor_novo,
        atual.idx_inpc_antes / ant.idx_inpc_antes AS fator_inpc,
        atual.idx_ipca_antes / ant.idx_ipca_antes AS fator_ipca
    FROM reajustes r
    JOIN base atual ON atual.mes = r.mes
    JOIN base ant   ON ant.mes   = r.mes_anterior
    WHERE r.valor_antigo IS NOT NULL
),
ano AS (
    SELECT
        ano,
        COUNT(*)                                       AS reajustes,
        SUM(meses)                                     AS meses_cobertos,
        EXP(SUM(LN(valor_novo / valor_antigo)))         AS fator_nominal,
        EXP(SUM(LN(fator_inpc)))                        AS fator_inpc,
        EXP(SUM(LN(fator_ipca)))                        AS fator_ipca,
        MAX(valor_novo)                                 AS valor_final
    FROM reaj
    GROUP BY ano
)
SELECT
    ano,
    reajustes,
    meses_cobertos,
    valor_final,
    ROUND(100.0 * (fator_nominal - 1), 2)                  AS aumento_nominal_pct,
    ROUND(100.0 * (fator_inpc - 1), 2)                     AS inpc_pct,
    ROUND(100.0 * (fator_nominal / fator_inpc - 1), 2)     AS ganho_real_inpc_pct,
    ROUND(100.0 * (fator_nominal / fator_ipca - 1), 2)     AS ganho_real_ipca_pct,
    CASE
        WHEN 100.0 * (fator_nominal / fator_inpc - 1) >  0.05 THEN 'ganho'
        WHEN 100.0 * (fator_nominal / fator_inpc - 1) < -0.05 THEN 'perda'
        ELSE 'reposição'
    END                                                    AS resultado
FROM ano
ORDER BY ano;
