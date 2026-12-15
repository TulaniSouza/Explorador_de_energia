from pathlib import Path

import altair as alt

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="Explorador de energia",
    page_icon=":zap:",
    layout="wide",
)


@st.cache_data
def carregar_dados(caminho: str) -> pd.DataFrame:
    return pd.read_csv(caminho)


st.title(
    "A geração de energia no Brasil cresce com uma matriz cada vez mais diversificada"
)
st.write(
    "Fontes renováveis mantêm participação relevante, enquanto solar e eólica ganham importância ao longo do período."
)

caminho_csv = Path(__file__).resolve().parent / "energia_ons_mensal.csv"

if not caminho_csv.is_file():
    st.error(
        "Arquivo `energia_ons_mensal.csv` não encontrado. "
        "Coloque o CSV na mesma pasta do arquivo `app.py`."
    )
    st.stop()

try:
    dados = carregar_dados(str(caminho_csv))
except Exception as erro:
    st.error(f"Não foi possível abrir o arquivo CSV: {erro}")
    st.stop()

colunas_obrigatorias = {
    "ano",
    "mes",
    "regiao",
    "hidraulica_gwh",
    "termica_gwh",
    "eolica_gwh",
    "solar_gwh",
    "carga_gwh",
}
colunas_ausentes = colunas_obrigatorias.difference(dados.columns)

if colunas_ausentes:
    st.error(
        "O arquivo não possui todas as colunas esperadas. "
        f"Colunas ausentes: {', '.join(sorted(colunas_ausentes))}"
    )
    st.stop()

for coluna in [
    "hidraulica_gwh",
    "termica_gwh",
    "eolica_gwh",
    "solar_gwh",
    "carga_gwh",
]:
    dados[coluna] = pd.to_numeric(dados[coluna], errors="coerce").fillna(0)

numero_linhas = len(dados)
ano_inicial = int(dados["ano"].min())
ano_final = int(dados["ano"].max())
regioes = sorted(dados["regiao"].dropna().astype(str).unique())

st.caption(
    "Dados públicos do ONS (CC-BY) | "
    f"Período analisado: {ano_inicial} a {ano_final}"
)

st.sidebar.header("Filtros")

opcao_regiao = st.sidebar.selectbox(
    "Região",
    ["Brasil"] + regioes,
)

intervalo_anos = st.sidebar.slider(
    "Intervalo de anos",
    min_value=ano_inicial,
    max_value=ano_final,
    value=(ano_inicial, ano_final),
)

dados_filtrados = dados[
    dados["ano"].between(intervalo_anos[0], intervalo_anos[1])
]

if opcao_regiao != "Brasil":
    dados_filtrados = dados_filtrados[
        dados_filtrados["regiao"] == opcao_regiao
    ]

fontes = {
    "Hidráulica": "hidraulica_gwh",
    "Térmica": "termica_gwh",
    "Eólica": "eolica_gwh",
    "Solar": "solar_gwh",
}

cores_fontes = {
    "Hidráulica": "#1F77B4",
    "Térmica": "#FF7F0E",
    "Eólica": "#20B2AA",
    "Solar": "#FFD700",
}

dados_filtrados["geracao_total_gwh"] = dados_filtrados[
    list(fontes.values())
].sum(axis=1)
dados_filtrados["renovavel_gwh"] = dados_filtrados[
    ["hidraulica_gwh", "eolica_gwh", "solar_gwh"]
].sum(axis=1)

geracao_total = dados_filtrados["geracao_total_gwh"].sum()
geracao_renovavel = dados_filtrados["renovavel_gwh"].sum()
percentual_renovavel = (
    geracao_renovavel / geracao_total * 100 if geracao_total else 0
)

dados_primeiro_ano = dados_filtrados[
    dados_filtrados["ano"] == intervalo_anos[0]
]
dados_ultimo_ano = dados_filtrados[
    dados_filtrados["ano"] == intervalo_anos[1]
]

solar_primeiro_ano = dados_primeiro_ano["solar_gwh"].sum()
solar_ultimo_ano = dados_ultimo_ano["solar_gwh"].sum()

coluna_geracao, coluna_renovavel, coluna_solar = st.columns(3)

coluna_geracao.metric(
    "Geração total",
    f"{geracao_total:,.0f} GWh".replace(",", "."),
)
coluna_renovavel.metric(
    "Participação renovável",
    f"{percentual_renovavel:.1f}%".replace(".", ","),
)
if solar_primeiro_ano:
    aumento_solar = solar_ultimo_ano - solar_primeiro_ano
    coluna_solar.metric(
        "Aumento solar",
        f"+{aumento_solar:,.0f} GWh".replace(",", "."),
    )
else:
    coluna_solar.metric(
        "Aumento solar",
        "Sem geração solar no primeiro ano",
    )

st.subheader("Geração por fonte ao longo do tempo")

dados_mensais = dados_filtrados.copy()
dados_mensais["ano_mes"] = pd.to_datetime(
    dados_mensais["ano"].astype(str)
    + "-"
    + dados_mensais["mes"].astype(str).str.zfill(2),
    format="%Y-%m",
)

dados_mensais = (
    dados_mensais
    .groupby("ano_mes", as_index=False)[list(fontes.values())]
    .sum()
)
dados_mensais = dados_mensais.rename(
    columns={
        "hidraulica_gwh": "Hidráulica",
        "termica_gwh": "Térmica",
        "eolica_gwh": "Eólica",
        "solar_gwh": "Solar",
    }
)
dados_mensais = dados_mensais.set_index("ano_mes")

dados_mensais_longo = dados_mensais.reset_index().melt(
    id_vars="ano_mes",
    var_name="Fonte",
    value_name="Geração (GWh)",
)

grafico_linhas = (
    alt.Chart(dados_mensais_longo)
    .mark_line(
        point=False,
    )
    .encode(
        x=alt.X("ano_mes:T", title="Mês"),
        y=alt.Y("Geração (GWh):Q", title="Geração (GWh)"),
        color=alt.Color(
            "Fonte:N",
            scale=alt.Scale(
                domain=list(cores_fontes),
                range=list(cores_fontes.values()),
            ),
            legend=alt.Legend(title="Fonte"),
        ),
        strokeWidth=alt.condition(
            alt.datum.Fonte == "Solar",
            alt.value(5),
            alt.value(2),
        ),
        opacity=alt.condition(
            alt.datum.Fonte == "Solar",
            alt.value(1),
            alt.value(0.55),
        ),
        tooltip=[
            alt.Tooltip("ano_mes:T", title="Mês"),
            alt.Tooltip("Fonte:N"),
            alt.Tooltip("Geração (GWh):Q", format=",.1f"),
        ],
    )
)

inicio_intervalo = pd.Timestamp(year=intervalo_anos[0], month=1, day=1)
fim_intervalo = pd.Timestamp(year=intervalo_anos[1], month=12, day=1)
marco_maio_2023 = pd.Timestamp(year=2023, month=5, day=1)

if inicio_intervalo <= marco_maio_2023 <= fim_intervalo:
    referencia_maio_2023 = pd.DataFrame(
        {
            "Data": [marco_maio_2023],
            "Nota": ["A partir daqui, inclui geração distribuída"],
        }
    )

    linha_maio_2023 = (
        alt.Chart(referencia_maio_2023)
        .mark_rule(
            strokeDash=[6, 4],
            color="#6B7280",
            size=2,
        )
        .encode(x="Data:T")
    )

    nota_maio_2023 = (
        alt.Chart(referencia_maio_2023)
        .mark_text(
            align="left",
            dx=8,
            dy=-8,
            fontSize=12,
        )
        .encode(
            x="Data:T",
            y=alt.value(20),
            text="Nota:N",
        )
    )

    grafico_linhas = (
        grafico_linhas
        + linha_maio_2023
        + nota_maio_2023
    )

st.altair_chart(grafico_linhas, use_container_width=True)

st.subheader(f"Percentual de cada fonte em {intervalo_anos[1]}")

dados_ultimo_ano = dados_filtrados[
    dados_filtrados["ano"] == intervalo_anos[1]
]

if dados_ultimo_ano.empty:
    st.info("Não há dados para o último ano do intervalo selecionado.")
else:
    resumo_fontes = pd.DataFrame(
        {
            "Fonte": list(dados_mensais.columns),
            "Geração (GWh)": [
                dados_ultimo_ano[coluna].sum()
                for coluna in fontes.values()
            ],
        }
    )
    total_geracao = resumo_fontes["Geração (GWh)"].sum()

    if total_geracao:
        resumo_fontes["Percentual"] = (
            resumo_fontes["Geração (GWh)"] / total_geracao * 100
        )
    else:
        resumo_fontes["Percentual"] = 0

    grafico_barras = (
        alt.Chart(resumo_fontes)
        .mark_bar()
        .encode(
            x=alt.X("Fonte:N", title="Fonte"),
            y=alt.Y("Percentual:Q", title="Percentual (%)"),
            color=alt.Color(
                "Fonte:N",
                scale=alt.Scale(
                    domain=list(cores_fontes),
                    range=list(cores_fontes.values()),
                ),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip("Fonte:N"),
                alt.Tooltip("Geração (GWh):Q", format=",.1f"),
                alt.Tooltip("Percentual:Q", format=".2f"),
            ],
        )
    )
    st.altair_chart(grafico_barras, use_container_width=True)

st.subheader("Regiões")
st.write(", ".join(regioes))

st.subheader("Primeiras linhas")
st.dataframe(dados.head(10), use_container_width=True)

st.markdown(
    "---\n"
    "**Fonte:** ONS, Dados Abertos, Balanço de Energia nos Subsistemas. "
    "Licença CC-BY."
)
