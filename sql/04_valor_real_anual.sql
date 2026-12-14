-- Pergunta: quanto valia o salário mínimo de cada ano em reais de hoje?
-- Para cada ano: o valor nominal mais alto do ano (o que valeu depois do
-- reajuste), o salário real médio dos meses do ano (pelo IPCA, em reais do
-- último mês da série) e quanto isso representa do salário real de hoje.
-- 1994 tem só jul a dez; o último ano vai até o último mês com IPCA.
WITH hoje AS (
    SELECT salario_real AS real_hoje FROM base ORDER BY mes DESC LIMIT 1
)
SELECT
    b.ano,
    COUNT(*)                                        AS meses,
    MAX(b.salario)                                  AS valor_nominal,
    ROUND(AVG(b.salario_real), 2)                   AS valor_real_medio,
    ROUND(MAX(b.salario_real), 2)                   AS valor_real_maximo,
    ROUND(100.0 * AVG(b.salario_real) / h.real_hoje, 1) AS pct_do_valor_de_hoje
FROM base b
CROSS JOIN hoje h
GROUP BY b.ano
ORDER BY b.ano;
