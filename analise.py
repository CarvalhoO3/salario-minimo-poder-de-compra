"""
Poder de compra do salário mínimo desde o início do real (jul/1994):
quanto ele ganhou descontando a inflação, ano a ano e reajuste a reajuste.

O que faz:
1. Baixa (se ainda não estiverem em dados/) três séries do SGS do Banco Central:
   salário mínimo (1619), IPCA mensal (433) e INPC mensal (188).
2. Confere os dados e grava num banco SQLite (dados/salario.sqlite, recriado a cada execução).
3. Roda as consultas da pasta sql/ e salva cada resultado em resultados/.
4. Gera os gráficos em graficos/, resultados/numeros.json, resultados/conclusoes.md,
   resultados/painel_dados.json, o painel.html (a partir de painel_modelo.html)
   e a imagem do post linkedin-imagem.png.

Como rodar:  python -I analise.py
(para baixar tudo de novo, apague a pasta dados/ antes)

Análise de dados históricos. Não é recomendação de investimento.
"""
import html
import json
from string import Template
import sqlite3
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests

sys.stdout.reconfigure(encoding="utf-8")

PASTA = Path(__file__).resolve().parent
DADOS = PASTA / "dados"
SQL = PASTA / "sql"
GRAFICOS = PASTA / "graficos"
RESULTADOS = PASTA / "resultados"
BANCO = DADOS / "salario.sqlite"

SGS = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados"
SERIES = {"salario": 1619, "ipca": 433, "inpc": 188}
INICIO = "1994-07"  # primeiro mês do real; antes disso o salário estava em outra moeda
# último mês da análise, fixo para que os números se repitam quando o SGS publicar meses novos
FIM = "2026-10"

# identidade própria deste projeto (a mesma do painel): papel creme, tinta marrom-escura,
# azul-tinta para ganho, tijolo para perda (par seguro para daltonismo) e verde-claro de grifo
AZUL = "#22508F"      # ganho real
VERMELHO = "#C0532B"  # perda real
CINZA = "#8A8178"     # reposição (sem ganho nem perda)
TEXTO = "#221A14"
TEXTO_2 = "#5A4E44"
PAPEL = "#F5F0E6"
GRAFITE = "#5A4E44"
MARCA_TEXTO = "#B5D68A"
GRADE = "#E6DFD2"
MESES = "jan fev mar abr mai jun jul ago set out nov dez".split()

plt.rcParams.update({
    "font.family": ["Segoe UI", "DejaVu Sans"],
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#B8AE9F",
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.titlepad": 12,
    "text.color": TEXTO,
    "axes.labelcolor": "#444444",
    "xtick.color": "#444444",
    "ytick.color": "#444444",
})


# ---------- formatação no padrão brasileiro ----------

def br(valor, casas=1):
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "_").replace(".", ",").replace("_", ".")


def reais(valor, casas=2):
    return "R$ " + br(valor, casas)


def sinal(valor, casas=1):
    return ("+" if valor > 0 else "") + br(valor, casas)


def rotulo_mes(mes):
    ano, numero = mes.split("-")
    return f"{MESES[int(numero) - 1]}/{ano}"


# ---------- 1. download ----------

def baixar():
    DADOS.mkdir(exist_ok=True)
    for nome, codigo in SERIES.items():
        arquivo = DADOS / f"sgs_{codigo}.json"
        if arquivo.exists():
            continue
        print(f"Baixando {nome} (SGS {codigo})...")
        r = requests.get(SGS.format(codigo=codigo), params={"formato": "json"}, timeout=180)
        r.raise_for_status()
        arquivo.write_bytes(r.content)


# ---------- 2. conferência e banco ----------

def ler_serie(nome, codigo):
    df = pd.DataFrame(json.loads((DADOS / f"sgs_{codigo}.json").read_text(encoding="utf-8")))
    datas = pd.to_datetime(df["data"], format="%d/%m/%Y")
    df["mes"] = datas.dt.strftime("%Y-%m")
    df[nome] = pd.to_numeric(df["valor"], errors="coerce")
    esperados = pd.period_range(df["mes"].min(), df["mes"].max(), freq="M").astype(str)
    faltando = sorted(set(esperados) - set(df["mes"]))
    print(f"  {nome} (SGS {codigo}): {len(df)} meses, de {df['mes'].min()} a {df['mes'].max()}; "
          f"{int(df[nome].isna().sum())} vazios; {int(df['mes'].duplicated().sum())} meses repetidos; "
          f"{int((datas.dt.day != 1).sum())} datas fora do dia 1; meses faltando: {len(faltando)}")
    return df[["mes", nome]]


def carregar_banco():
    BANCO.unlink(missing_ok=True)
    print("Conferência dos dados")
    series = [ler_serie(nome, codigo) for nome, codigo in SERIES.items()]
    df = series[0]
    for outra in series[1:]:
        df = df.merge(outra, on="mes", how="outer")
    df = df[df["mes"] >= INICIO].sort_values("mes")
    # a análise vai até FIM; meses publicados depois disso ficam fora da conta
    cortados = df[df["mes"] > FIM]["mes"].tolist()
    df = df[df["mes"] <= FIM]
    fim = df.dropna()["mes"].max()
    if fim != FIM:
        raise SystemExit(f"Os dados em dados/ não têm salário, IPCA e INPC até {FIM}; apague a pasta e rode de novo.")
    buracos = int(df.isna().any(axis=1).sum())
    print(f"  Base da análise: {len(df)} meses, de {df['mes'].min()} a {fim}; "
          f"{buracos} meses com algum valor faltando; "
          f"meses depois de {FIM} (fora da conta): {cortados or 'nenhum'}")
    print(f"  Salário entre {reais(df['salario'].min())} e {reais(df['salario'].max())}; "
          f"quedas nominais: {int((df['salario'].diff() < 0).sum())}; "
          f"IPCA mensal entre {df['ipca'].min()}% e {df['ipca'].max()}%; "
          f"INPC mensal entre {df['inpc'].min()}% e {df['inpc'].max()}%")
    if buracos:
        raise SystemExit("Há meses sem algum dos três valores; confira os arquivos em dados/.")
    con = sqlite3.connect(BANCO)
    df.to_sql("serie", con, index=False)
    con.commit()
    return con


def rodar_consultas(con):
    RESULTADOS.mkdir(exist_ok=True)
    con.executescript((SQL / "00_views.sql").read_text(encoding="utf-8"))
    resultados = {}
    for arquivo in sorted(SQL.glob("*.sql")):
        if arquivo.stem == "00_views":
            continue
        df = pd.read_sql_query(arquivo.read_text(encoding="utf-8"), con)
        df.to_csv(RESULTADOS / f"{arquivo.stem}.csv", index=False, encoding="utf-8-sig")
        resultados[arquivo.stem] = df
        if arquivo.stem not in ("06_mensal", "07_ganho_por_partida"):
            print(f"\n{arquivo.name}\n{df.to_string(index=False)}")
    return resultados


# ---------- 3. números e conclusões ----------

def calcular_numeros(r):
    g = r["01_visao_geral"].iloc[0]
    reaj = r["02_reajustes"]
    ano = r["03_por_ano"]
    real = r["04_valor_real_anual"]
    ciclos = r["05_perda_entre_reajustes"]

    contagem = ano["resultado"].value_counts()
    maior = ano.loc[ano["ganho_real_inpc_pct"].idxmax()]
    menor = ano.loc[ano["ganho_real_inpc_pct"].idxmin()]
    anos_perda = ano[ano["resultado"] == "perda"]["ano"].astype(str).tolist()
    anos_repos = ano[ano["resultado"] == "reposição"]["ano"].astype(str).tolist()
    # janelas de 10 anos completos de reajustes, para comparar ritmos
    def ganho_periodo(a, b):
        parte = ano[(ano["ano"] >= a) & (ano["ano"] <= b)]
        fator = (1 + parte["ganho_real_inpc_pct"] / 100).prod()
        return (fator - 1) * 100
    decadas = {
        "1995_2004": ganho_periodo(1995, 2004),
        "2005_2014": ganho_periodo(2005, 2014),
        "2015_2024": ganho_periodo(2015, 2024),
    }
    ultimos = ano.tail(3)

    # perda entre reajustes: só ciclos completos de 12 meses (desde 2010 o reajuste é em janeiro)
    completos = ciclos[(ciclos["em_curso"] == 0)].copy()
    completos["meses"] = (pd.PeriodIndex(completos["fim"], freq="M")
                          - pd.PeriodIndex(completos["inicio"], freq="M")).map(lambda p: p.n) + 1
    doze = completos[completos["meses"] == 12]
    perda_media = doze["perda_real_pct"].mean()
    # desde 2010 o reajuste é todo ano em janeiro: ciclos de jan a dez
    recentes = doze[doze["inicio"] >= "2010-01"]
    perda_media_2010 = recentes["perda_real_pct"].mean()
    pior_ciclo = doze.loc[doze["perda_real_pct"].idxmin()]
    em_curso = ciclos[ciclos["em_curso"] == 1].iloc[0]

    real_idx = real.set_index("ano")
    r2000 = real_idx.loc[2000]
    r1995 = real_idx.loc[1995]

    mensal = r["06_mensal"]
    t = {
        "meses_base": str(len(mensal)),
        "salario_set1994": reais(mensal.loc[mensal["mes"] == "1994-09", "valor_nominal"].iloc[0]),
        "inpc_2025": br(ano.loc[ano["ano"] == 2025, "inpc_pct"].iloc[0]),
        "mes_inicio": rotulo_mes(g["mes_inicio"]),
        "mes_fim": rotulo_mes(g["mes_fim"]),
        "salario_inicio": reais(g["salario_inicio"]),
        "salario_inicio_real": reais(g["salario_inicio_real"]),
        "salario_2000": reais(g["salario_2000"]),
        "salario_2000_real": reais(g["salario_2000_real"]),
        "salario_fim": reais(g["salario_fim"]),
        "ipca_acum_desde_inicio": br(g["ipca_acum_desde_inicio_pct"], 0),
        "ipca_acum_desde_2000": br(g["ipca_acum_desde_2000_pct"], 0),
        "vezes_nominal": br(g["vezes_nominal_desde_inicio"]),
        "ganho_real_desde_inicio": br(g["ganho_real_desde_inicio_pct"], 0),
        "vezes_real_desde_inicio": br(g["vezes_real_desde_inicio"], 2),
        "ganho_real_desde_2000": br(g["ganho_real_desde_2000_pct"], 0),
        "vezes_real_desde_2000": br(g["vezes_real_desde_2000"], 2),
        "anos_total": str(len(ano)),
        "ano_primeiro": str(int(ano["ano"].min())),
        "ano_ultimo": str(int(ano["ano"].max())),
        "reajustes_total": str(len(reaj)),
        "anos_ganho": str(int(contagem.get("ganho", 0))),
        "anos_perda": str(int(contagem.get("perda", 0))),
        "anos_reposicao": str(int(contagem.get("reposição", 0))),
        "lista_anos_perda": ", ".join(anos_perda),
        "lista_anos_reposicao": ", ".join(anos_repos) or "nenhum",
        "maior_ganho_ano": str(int(maior["ano"])),
        "maior_ganho_pct": sinal(maior["ganho_real_inpc_pct"]),
        "maior_ganho_nominal": br(maior["aumento_nominal_pct"]),
        "maior_ganho_inpc": br(maior["inpc_pct"]),
        "menor_ano": str(int(menor["ano"])),
        "menor_pct": sinal(menor["ganho_real_inpc_pct"]),
        "ganho_1995_2004": sinal(decadas["1995_2004"], 0),
        "ganho_2005_2014": sinal(decadas["2005_2014"], 0),
        "ganho_2015_2024": sinal(decadas["2015_2024"], 0),
        "ultimos_anos": "; ".join(
            f"{int(a)}: {sinal(gn, 1)}% (aumento de {br(n)}% contra INPC de {br(i)}% em {m} meses)"
            for a, gn, n, i, m in zip(ultimos["ano"], ultimos["ganho_real_inpc_pct"],
                                      ultimos["aumento_nominal_pct"], ultimos["inpc_pct"],
                                      ultimos["meses_cobertos"])),
        "ciclos_12_meses": str(len(doze)),
        "ciclo_primeiro": str(doze["inicio"].min()[:4]),
        "ciclo_ultimo": str(doze["inicio"].max()[:4]),
        "perda_media_ciclo": br(abs(perda_media), 1),
        "perda_media_ciclo_reais": reais(abs(perda_media) / 100 * g["salario_fim"], 0),
        "ciclos_2010": str(len(recentes)),
        "ciclo_2010_ultimo": str(recentes["inicio"].max()[:4]),
        "perda_media_2010": br(abs(perda_media_2010), 1),
        "perda_media_2010_reais": reais(abs(perda_media_2010) / 100 * g["salario_fim"], 0),
        "perda_2010_min": br(abs(recentes["perda_real_pct"].max()), 1),
        "perda_2010_max": br(abs(recentes["perda_real_pct"].min()), 1),
        "nominal_ultimos_min": br(ultimos["aumento_nominal_pct"].min()),
        "nominal_ultimos_max": br(ultimos["aumento_nominal_pct"].max()),
        "pior_ciclo_ano": doze.loc[pior_ciclo.name, "inicio"][:4],
        "pior_ciclo_pct": br(abs(pior_ciclo["perda_real_pct"]), 1),
        "em_curso_inicio": rotulo_mes(em_curso["inicio"]),
        "em_curso_fim": rotulo_mes(em_curso["fim"]),
        "em_curso_perda": br(abs(em_curso["perda_real_pct"]), 1),
        "real_1995_medio": reais(r1995["valor_real_medio"], 0),
        "pct_1995_de_hoje": br(r1995["pct_do_valor_de_hoje"], 0),
        "real_2000_medio": reais(r2000["valor_real_medio"], 0),
        "pct_2000_de_hoje": br(r2000["pct_do_valor_de_hoje"], 0),
    }

    conclusoes = [
        f"Poder de compra: o salário mínimo de {t['mes_inicio']} era {t['salario_inicio']}, que em "
        f"preços de {t['mes_fim']} (corrigido pelo IPCA) equivalem a {t['salario_inicio_real']}. "
        f"Em {t['mes_fim']} ele é {t['salario_fim']}. Descontada a inflação, o ganho real foi de "
        f"{t['ganho_real_desde_inicio']}%: o salário de hoje compra {t['vezes_real_desde_inicio']} "
        f"vezes o que comprava no início do real. No mesmo período o IPCA acumulou "
        f"{t['ipca_acum_desde_inicio']}% e o valor nominal subiu {t['vezes_nominal']} vezes.",
        f"Desde {rotulo_mes('2000-01')}: o salário era {t['salario_2000']} ({t['salario_2000_real']} em "
        f"preços de {t['mes_fim']}). O ganho real até {t['mes_fim']} foi de {t['ganho_real_desde_2000']}% "
        f"({t['vezes_real_desde_2000']} vezes), com IPCA acumulado de {t['ipca_acum_desde_2000']}%.",
        f"Ano a ano, contra o INPC dos meses em que o valor antigo valeu: de {t['ano_primeiro']} a "
        f"{t['ano_ultimo']} foram {t['reajustes_total']} reajustes em {t['anos_total']} anos. "
        f"{t['anos_ganho']} anos tiveram ganho real, {t['anos_perda']} tiveram perda "
        f"({t['lista_anos_perda']}) e {t['anos_reposicao']} só repuseram a inflação "
        f"({t['lista_anos_reposicao']}). O maior ganho foi em {t['maior_ganho_ano']} "
        f"({t['maior_ganho_pct']}%: aumento de {t['maior_ganho_nominal']}% contra INPC de "
        f"{t['maior_ganho_inpc']}%); o pior resultado foi em {t['menor_ano']} ({t['menor_pct']}%).",
        f"Por décadas de reajustes, o ganho real acumulado foi de {t['ganho_1995_2004']}% em 1995-2004, "
        f"{t['ganho_2005_2014']}% em 2005-2014 e {t['ganho_2015_2024']}% em 2015-2024. "
        f"Últimos anos: {t['ultimos_anos']}.",
        f"Entre um reajuste e outro o salário perde poder de compra mês a mês. Nos "
        f"{t['ciclos_12_meses']} ciclos de 12 meses (os que começaram com os reajustes de "
        f"{t['ciclo_primeiro']} a {t['ciclo_ultimo']}), o valor real no último mês antes do reajuste ficou, em média, "
        f"{t['perda_media_ciclo']}% abaixo do valor do primeiro mês (pelo IPCA). Sobre o salário de "
        f"hoje, isso dá cerca de {t['perda_media_ciclo_reais']} a menos por mês no fim do ciclo. "
        f"A maior perda foi no ciclo de {t['pior_ciclo_ano']} ({t['pior_ciclo_pct']}%). "
        f"Só nos {t['ciclos_2010']} ciclos de janeiro a dezembro (de 2010 a {t['ciclo_2010_ultimo']}), "
        f"a perda média foi de {t['perda_media_2010']}% (cerca de {t['perda_media_2010_reais']} "
        f"sobre o salário de hoje), variando de {t['perda_2010_min']}% a {t['perda_2010_max']}%. "
        f"No ciclo atual, de {t['em_curso_inicio']} a {t['em_curso_fim']}, a perda já é de "
        f"{t['em_curso_perda']}%.",
        "IC_PERDA",
        f"Em reais de {t['mes_fim']}, o salário mínimo médio de 1995 valia {t['real_1995_medio']} "
        f"({t['pct_1995_de_hoje']}% do valor de hoje) e o de 2000 valia {t['real_2000_medio']} "
        f"({t['pct_2000_de_hoje']}% do valor de hoje).",
    ]
    t.update(teste_decadas(ano))
    t.update(intervalo_perda(recentes["perda_real_pct"].abs().to_numpy(), g["salario_fim"]))
    conclusoes[conclusoes.index("IC_PERDA")] = (
        f"Intervalo da perda dentro do ano: reamostrando os {t['ciclos_2010']} ciclos de janeiro a "
        f"dezembro {t['ic_reamostragens']} vezes (bootstrap), o intervalo de 95% da perda média vai de "
        f"{t['ic_perda_min']}% a {t['ic_perda_max']}% ({t['ic_perda_min_reais']} a "
        f"{t['ic_perda_max_reais']} sobre o salário de hoje). Com só {t['ciclos_2010']} anos, e anos "
        f"vizinhos que podem não ser independentes, esse intervalo é aproximado e pode estar estreito demais.")
    conclusoes.append(
        f"Teste estatístico: o ganho real médio por ano caiu de {t['teste_media_a']}% em 2005-2014 "
        f"para {t['teste_media_b']}% em 2015-2024 (diferença de {t['teste_diferenca']} pontos). "
        f"Num teste de permutação, que embaralha os 20 anos entre as duas décadas "
        f"{t['teste_permutacoes']} vezes, uma diferença desse tamanho ou maior só apareceu por "
        f"acaso em {t['teste_p_pct']}% das vezes (p unilateral = {t['teste_p']}; bilateral = "
        f"{t['teste_p_bilateral']}). As décadas foram escolhidas olhando a série e anos vizinhos não "
        f"são independentes, então o p-valor é otimista; o teste indica que a queda dificilmente é "
        f"acaso, mas não diz a causa.")
    return t, conclusoes


def intervalo_perda(perdas, salario_hoje, reamostragens=10_000):
    """Intervalo de 95% da perda média de janeiro a dezembro, por bootstrap de percentis.

    Sorteia, com reposição, conjuntos do mesmo tamanho a partir dos ciclos observados e
    guarda a média de cada sorteio; o intervalo vai do percentil 2,5 ao 97,5 dessas médias.
    Semente fixa para repetir o resultado.
    """
    rng = np.random.default_rng(42)
    medias = rng.choice(perdas, size=(reamostragens, len(perdas)), replace=True).mean(axis=1)
    baixo, alto = np.percentile(medias, [2.5, 97.5])
    return {
        "ic_reamostragens": br(reamostragens, 0),
        "ic_perda_min": br(baixo, 1),
        "ic_perda_max": br(alto, 1),
        "ic_perda_min_reais": reais(baixo / 100 * salario_hoje, 0),
        "ic_perda_max_reais": reais(alto / 100 * salario_hoje, 0),
    }


def teste_decadas(ano, permutacoes=100_000):
    """Teste de permutação: a média do ganho real anual de 2005-2014 é maior que a de 2015-2024?

    Se a década não fizesse diferença, trocar os anos de lado ao acaso daria diferenças
    tão grandes quanto a observada com frequência. O p-valor é a fração das trocas
    com diferença igual ou maior (teste unilateral). O bilateral conta as trocas com
    diferença, em valor absoluto, igual ou maior. Semente fixa para repetir o resultado.
    """
    a = ano[(ano["ano"] >= 2005) & (ano["ano"] <= 2014)]["ganho_real_inpc_pct"].to_numpy()
    b = ano[(ano["ano"] >= 2015) & (ano["ano"] <= 2024)]["ganho_real_inpc_pct"].to_numpy()
    observada = a.mean() - b.mean()
    juntos = np.concatenate([a, b])
    rng = np.random.default_rng(42)
    maiores = extremos = 0
    for _ in range(permutacoes):
        rng.shuffle(juntos)
        dif = juntos[:len(a)].mean() - juntos[len(a):].mean()
        if dif >= observada - 1e-12:
            maiores += 1
        if abs(dif) >= abs(observada) - 1e-12:
            extremos += 1
    p = (maiores + 1) / (permutacoes + 1)
    p_bilateral = (extremos + 1) / (permutacoes + 1)
    return {
        "teste_media_a": br(a.mean(), 1),
        "teste_media_b": br(b.mean(), 1),
        "teste_diferenca": br(observada, 1),
        "teste_permutacoes": br(permutacoes, 0),
        "teste_p": br(p, 4),
        "teste_p_pct": br(p * 100, 2),
        "teste_p_bilateral": br(p_bilateral, 4),
    }


# ---------- 4. gráficos ----------

def salvar(fig, nome):
    fig.tight_layout()
    fig.savefig(GRAFICOS / nome, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def eixo_limpo(ax):
    ax.grid(axis="y", color=GRADE)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", length=0)


def grafico_valor_real(mensal, t):
    fig, ax = plt.subplots(figsize=(10, 4.8))
    x = pd.to_datetime(mensal["mes"])
    ax.plot(x, mensal["valor_real"], color=AZUL, linewidth=2)
    ax.fill_between(x, mensal["valor_real"], color=AZUL, alpha=0.08)
    pontos = ((mensal["mes"].iloc[0], t["mes_inicio"], "left", -34),
              ("2000-01", "jan/2000", "center", -34),
              (mensal["mes"].iloc[-1], t["mes_fim"], "right", 14))
    for mes, rotulo, alinhar, deslocamento in pontos:
        linha = mensal[mensal["mes"] == mes].iloc[0]
        ax.scatter(pd.to_datetime(mes), linha["valor_real"], color=TEXTO, s=28, zorder=3)
        ax.annotate(f"{rotulo}\n{reais(linha['valor_real'], 0)}",
                    (pd.to_datetime(mes), linha["valor_real"]), xytext=(0, deslocamento),
                    textcoords="offset points", ha=alinhar, fontsize=9.5, color=TEXTO)
    ax.set_ylim(0, mensal["valor_real"].max() * 1.22)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"R$ {br(v, 0)}"))
    eixo_limpo(ax)
    ax.set_title(f"Salário mínimo em reais de {t['mes_fim']} (corrigido pelo IPCA)\n"
                 f"o serrote: o valor sobe no reajuste e cai mês a mês com a inflação")
    salvar(fig, "valor_real_mensal.png")


def grafico_ganho_ano(ano):
    fig, ax = plt.subplots(figsize=(11, 4.8))
    cores = {"ganho": AZUL, "perda": VERMELHO, "reposição": CINZA}
    x = list(range(len(ano)))
    ax.bar(x, ano["ganho_real_inpc_pct"], color=[cores[c] for c in ano["resultado"]], width=0.72)
    ax.axhline(0, color="#B8AE9F", linewidth=1)
    for i, v in zip(x, ano["ganho_real_inpc_pct"]):
        if abs(v) >= 4:
            ax.text(i, v + (0.4 if v > 0 else -0.4), sinal(v), ha="center",
                    va="bottom" if v > 0 else "top", fontsize=8.5)
    ax.set_xticks(x)
    ax.set_xticklabels([str(a) if a % 2 == 0 else "" for a in ano["ano"]], fontsize=9)
    ax.set_ylabel("ganho real no ano (%)")
    eixo_limpo(ax)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=AZUL, label="ganho real"),
                       Patch(color=CINZA, label="só repôs a inflação"),
                       Patch(color=VERMELHO, label="perda real")],
              frameon=False, loc="upper right", fontsize=9.5)
    ax.set_title("Ganho real de cada ano de reajuste, descontado o INPC\n"
                 "inflação dos meses em que o valor anterior valeu; 1994 = só set/1994")
    salvar(fig, "ganho_real_por_ano.png")


def grafico_perda_ciclo(ciclos):
    df = ciclos[ciclos["inicio"] >= "2010-01"].copy()
    fig, ax = plt.subplots(figsize=(10, 4.2))
    x = list(range(len(df)))
    valores = -df["perda_real_pct"]
    cores = [CINZA if c else VERMELHO for c in df["em_curso"]]
    ax.bar(x, valores, color=cores, width=0.66)
    for i, v in zip(x, valores):
        ax.text(i, v + 0.15, br(abs(v)), ha="center", fontsize=8.5)
    rotulos = []
    for inicio, em in zip(df["inicio"], df["em_curso"]):
        r = rotulo_mes(inicio).replace("/20", "/")
        rotulos.append(r + ("*" if em else ""))
    ax.set_xticks(x)
    ax.set_xticklabels(rotulos, fontsize=8.5, rotation=45, ha="right")
    ax.set_ylim(0, valores.max() * 1.2)
    ax.set_ylabel("perda de poder de compra (%)")
    eixo_limpo(ax)
    ax.set_title("Quanto o salário perde entre um reajuste e o próximo (IPCA)\n"
                 "do primeiro ao último mês de cada valor; * ciclo ainda em curso (cinza);\n"
                 "mar/11, fev/20 e mai/23 foram reajustes no meio do ano")
    salvar(fig, "perda_entre_reajustes.png")


# ---------- 5. dados, painel e imagem do post ----------

def linha_tabela(celulas):
    """Uma linha <tr>; cada célula é (texto, classe, valor para ordenar)."""
    tds = "".join(f'<td class="{c}" data-v="{html.escape(str(v))}">{html.escape(t)}</td>'
                  for t, c, v in celulas)
    return f"<tr>{tds}</tr>"


def gerar_painel(t, conclusoes, r):
    reaj = r["02_reajustes"]
    dados = {
        "texto": t,
        "conclusoes": conclusoes,
        "visao_geral": r["01_visao_geral"].to_dict("records"),
        "reajustes": reaj.to_dict("records"),
        "por_ano": r["03_por_ano"].to_dict("records"),
        "valor_real_anual": r["04_valor_real_anual"].to_dict("records"),
        "ciclos": r["05_perda_entre_reajustes"].to_dict("records"),
        "mensal": r["06_mensal"].to_dict("records"),
        "partida": r["07_ganho_por_partida"].to_dict("records"),
    }
    (RESULTADOS / "painel_dados.json").write_text(json.dumps(dados, ensure_ascii=False),
                                                  encoding="utf-8")
    # o painel leva só o que os gráficos usam (o texto já vai escrito no HTML)
    embutido = {k: dados[k] for k in ("reajustes", "por_ano", "valor_real_anual",
                                      "ciclos", "mensal", "partida")}
    embutido["fim"] = t["mes_fim"]
    # tabelas já preenchidas no HTML, para funcionarem sem JavaScript
    linhas_reaj = "\n".join(linha_tabela([
        (rotulo_mes(a.mes), "", a.mes),
        (reais(a.valor_antigo), "num", a.valor_antigo),
        (reais(a.valor_novo), "num", a.valor_novo),
        (str(int(a.meses_no_valor_antigo)), "num", a.meses_no_valor_antigo),
        (br(a.aumento_nominal_pct, 2) + "%", "num", a.aumento_nominal_pct),
        (br(a.inpc_periodo_pct, 2) + "%", "num", a.inpc_periodo_pct),
        (sinal(a.ganho_real_inpc_pct, 2) + "%", "num " + ("neg" if a.ganho_real_inpc_pct < -0.05 else ""),
         a.ganho_real_inpc_pct),
        (sinal(a.ganho_real_ipca_pct, 2) + "%", "num " + ("neg" if a.ganho_real_ipca_pct < -0.05 else ""),
         a.ganho_real_ipca_pct),
    ]) for a in reaj.itertuples())
    linhas_anual = "\n".join(linha_tabela([
        (str(int(a.ano)), "", a.ano),
        (reais(a.valor_nominal), "num", a.valor_nominal),
        (reais(a.valor_real_medio, 0), "num", a.valor_real_medio),
        (br(a.pct_do_valor_de_hoje, 0) + "%", "num", a.pct_do_valor_de_hoje),
    ]) for a in r["04_valor_real_anual"].itertuples())

    valores = {chave: html.escape(str(valor)) for chave, valor in t.items()}
    valores["reajustes_linhas"] = linhas_reaj
    valores["anual_linhas"] = linhas_anual
    valores["perda_media_2010_num"] = t["perda_media_2010"].replace(",", ".")  # para o JS
    # "</" escapado para o JSON não fechar a tag <script> por engano
    valores["dados_json"] = json.dumps(embutido, ensure_ascii=False).replace("</", "<\\/")
    modelo = Template((PASTA / "painel_modelo.html").read_text(encoding="utf-8"))
    (PASTA / "painel.html").write_text(modelo.substitute(valores), encoding="utf-8")


def imagem_linkedin(mensal, t):
    """Imagem 1080x1350 para o post: o número principal e o gráfico que prova."""
    fig = plt.figure(figsize=(7.2, 9), dpi=150, facecolor=PAPEL)
    fig.text(0.07, 0.935, f"SALÁRIO MÍNIMO · BANCO CENTRAL (SGS) · {t['mes_inicio'].upper()} A "
             f"{t['mes_fim'].upper()}", fontsize=10.5, color=GRAFITE, fontweight="bold")
    fig.text(0.07, 0.80, f"{t['vezes_real_desde_inicio']} vezes", fontsize=62, fontweight="bold", color=TEXTO)
    fig.text(0.07, 0.700, f"o que o salário mínimo de {t['mes_fim']} compra\n"
             f"em relação ao de {t['mes_inicio']}, descontada a inflação\n"
             f"(ganho real de {t['ganho_real_desde_inicio']}% pelo IPCA)",
             fontsize=14.5, color=TEXTO, linespacing=1.35)
    ax = fig.add_axes([0.13, 0.20, 0.81, 0.40], facecolor=PAPEL)
    x = pd.to_datetime(mensal["mes"])
    ax.plot(x, mensal["valor_real"], color=AZUL, linewidth=2)
    ax.fill_between(x, mensal["valor_real"], color=AZUL, alpha=0.07)
    for mes, rotulo, alinhar, desloca in ((mensal["mes"].iloc[0], t["mes_inicio"], "left", -40),
                                          (mensal["mes"].iloc[-1], t["mes_fim"], "right", 14)):
        v = mensal.loc[mensal["mes"] == mes, "valor_real"].iloc[0]
        ax.scatter(pd.to_datetime(mes), v, s=70, color=MARCA_TEXTO, edgecolor=TEXTO, linewidth=1.3, zorder=3)
        ax.annotate(f"{rotulo}\n{reais(v, 0)}", (pd.to_datetime(mes), v), xytext=(0, desloca),
                    textcoords="offset points", ha=alinhar, fontsize=11, fontweight="bold", color=TEXTO)
    ax.set_ylim(0, mensal["valor_real"].max() * 1.2)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"R$ {br(v, 0)}"))
    ax.grid(axis="y", color="#DDD4C4")
    ax.set_axisbelow(True)
    ax.tick_params(length=0, labelsize=10.5)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color("#C2B8A8")
    fig.text(0.07, 0.645, f"Salário mínimo de cada mês em reais de {t['mes_fim']} (IPCA)",
             fontsize=11.5, color=TEXTO, fontweight="bold")
    fig.text(0.07, 0.623, "o serrote: sobe no reajuste e cai mês a mês com a inflação",
             fontsize=10, color=GRAFITE)
    fig.text(0.07, 0.135, f"De 2010 a {t['ciclo_2010_ultimo']}, entre janeiro e dezembro, ele perdeu em média "
             f"{t['perda_media_2010']}% de poder de compra.", fontsize=9.5, color=GRAFITE)
    fig.text(0.07, 0.075, "Luan Carvalho · github.com/CarvalhoO3/salario-minimo-poder-de-compra",
             fontsize=11, color=TEXTO, fontweight="bold")
    fig.text(0.07, 0.05, "SQL com CTE e funções de janela (SQLite) · Python · dados abertos do Banco Central",
             fontsize=9.5, color=GRAFITE)
    fig.savefig(PASTA / "linkedin-imagem.png", dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def destaques(t):
    """Os 3 números do cartão do projeto no portfólio."""
    return [
        {"numero": f"{t['vezes_real_desde_inicio']} vezes",
         "texto": f"o poder de compra do mínimo de {t['mes_fim']} sobre o de {t['mes_inicio']} (IPCA)"},
        {"numero": f"{t['anos_ganho']} de {t['anos_total']}",
         "texto": "anos em que o reajuste deu ganho real sobre o INPC"},
        {"numero": f"{t['perda_media_2010']}%",
         "texto": f"de poder de compra perdido de janeiro a dezembro (média 2010-{t['ciclo_2010_ultimo']}; "
                  f"IC 95% de {t['ic_perda_min']}% a {t['ic_perda_max']}%)"},
    ]


def main():
    baixar()
    GRAFICOS.mkdir(exist_ok=True)
    con = carregar_banco()
    r = rodar_consultas(con)
    con.close()

    t, conclusoes = calcular_numeros(r)
    grafico_valor_real(r["06_mensal"], t)
    grafico_ganho_ano(r["03_por_ano"])
    grafico_perda_ciclo(r["05_perda_entre_reajustes"])

    (RESULTADOS / "numeros.json").write_text(
        json.dumps({"texto": t, "conclusoes": conclusoes, "destaques": destaques(t)},
                   ensure_ascii=False, indent=2),
        encoding="utf-8")
    (RESULTADOS / "conclusoes.md").write_text(
        "\n".join(f"{i}. {c}" for i, c in enumerate(conclusoes, start=1))
        + "\n\nAnálise de dados históricos. Não é recomendação de investimento.\n",
        encoding="utf-8")
    gerar_painel(t, conclusoes, r)
    imagem_linkedin(r["06_mensal"], t)

    # o README recebe as conclusões entre os marcadores, para o texto não ficar velho
    readme = PASTA / "README.md"
    if readme.exists():
        texto = readme.read_text(encoding="utf-8")
        inicio, fim = "<!-- CONCLUSOES:INICIO -->", "<!-- CONCLUSOES:FIM -->"
        if inicio in texto and fim in texto:
            bloco = "\n".join(f"{i}. {c}" for i, c in enumerate(conclusoes, start=1))
            antes, resto = texto.split(inicio, 1)
            depois = resto.split(fim, 1)[1]
            readme.write_text(f"{antes}{inicio}\n{bloco}\n{fim}{depois}", encoding="utf-8")

    print("\nConclusões")
    for i, c in enumerate(conclusoes, start=1):
        print(f"  {i}. {c}")
    print("\nPronto: graficos/, resultados/ e painel.html atualizados.")


if __name__ == "__main__":
    main()
