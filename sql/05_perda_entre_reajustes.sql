-- Pergunta: quanto poder de compra o salário perde entre um reajuste e o próximo?
-- Para cada valor em vigor, compara o salário real (IPCA) no primeiro mês
-- com o do último mês antes do reajuste seguinte. Ciclos ainda em curso
-- (o valor atual) aparecem com em_curso = 1.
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
