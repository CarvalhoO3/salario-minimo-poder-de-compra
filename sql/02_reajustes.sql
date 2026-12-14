-- Pergunta: cada reajuste repôs a inflação do período? Quanto deu de ganho real?
-- Para cada mudança de valor, compara o aumento nominal com a inflação
-- (INPC e IPCA) acumulada nos meses em que o valor antigo valeu:
-- do mês em que ele começou até o mês anterior ao reajuste.
-- Com o índice acumulado: idx(mês do reajuste - 1) / idx(mês anterior - 1),
-- que na base é idx_antes do mês do reajuste / idx_antes do mês anterior.
-- A primeira linha (jul/1994) é o ponto de partida e fica de fora.
-- Atenção: a regra legal desde 2024 usa o INPC de dez a nov (12 meses até
-- novembro do ano anterior); aqui a janela é a do tempo em que o valor antigo
-- valeu, igual para todos os anos, para comparar reajustes de meses diferentes.
SELECT
    r.mes,
    r.ano,
    r.mes_anterior,
    r.valor_antigo,
    r.valor_novo,
    (CAST(SUBSTR(r.mes, 1, 4) AS INTEGER) - CAST(SUBSTR(r.mes_anterior, 1, 4) AS INTEGER)) * 12
      + CAST(SUBSTR(r.mes, 6, 2) AS INTEGER) - CAST(SUBSTR(r.mes_anterior, 6, 2) AS INTEGER)
                                                               AS meses_no_valor_antigo,
    ROUND(100.0 * (r.valor_novo / r.valor_antigo - 1), 2)       AS aumento_nominal_pct,
    ROUND(100.0 * (atual.idx_inpc_antes / ant.idx_inpc_antes - 1), 2) AS inpc_periodo_pct,
    ROUND(100.0 * (atual.idx_ipca_antes / ant.idx_ipca_antes - 1), 2) AS ipca_periodo_pct,
    ROUND(100.0 * ((r.valor_novo / r.valor_antigo)
                   / (atual.idx_inpc_antes / ant.idx_inpc_antes) - 1), 2) AS ganho_real_inpc_pct,
    ROUND(100.0 * ((r.valor_novo / r.valor_antigo)
                   / (atual.idx_ipca_antes / ant.idx_ipca_antes) - 1), 2) AS ganho_real_ipca_pct
FROM reajustes r
JOIN base atual ON atual.mes = r.mes
JOIN base ant   ON ant.mes   = r.mes_anterior
WHERE r.valor_antigo IS NOT NULL
ORDER BY r.mes;
