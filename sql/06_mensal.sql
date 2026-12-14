-- Série mensal para gráfico e painel: valor nominal e valor em reais do
-- último mês da série, corrigido pelo IPCA (valor_real) e pelo INPC
-- (valor_real_inpc), mês a mês desde jul/1994.
SELECT
    mes,
    salario                     AS valor_nominal,
    ROUND(salario_real, 2)      AS valor_real,
    ROUND(salario * (SELECT idx_inpc FROM base ORDER BY mes DESC LIMIT 1) / idx_inpc, 2)
                                AS valor_real_inpc
FROM base
ORDER BY mes;
