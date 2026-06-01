import streamlit as st
import pandas as pd
import plotly.express as px

# Configuração da página
st.set_page_config(
    page_title="Painel de Desempenho de Vendas",
    layout="wide"
)

# Carregar a base de dados
vendas = pd.read_excel("Vendas_Base_de_Dados.xlsx")

# Calcular faturamento
vendas["Faturamento"] = vendas["Quantidade"] * vendas["Valor Unitário"]

# Cabeçalho
st.title("Painel de Desempenho de Vendas")
st.write(
    "Este dashboard permite analisar o faturamento das lojas, "
    "filtrar produtos e visualizar a participação de cada item nas vendas."
)

# Sidebar
st.sidebar.header("Filtros de análise")

# Filtro de loja
lojas = sorted(vendas["Loja"].unique())
loja_selecionada = st.sidebar.selectbox("Selecione a loja:", lojas)

# Filtro de produto
produtos_loja = sorted(vendas[vendas["Loja"] == loja_selecionada]["Produto"].unique())
produtos = ["Todos os produtos"] + produtos_loja

produto_selecionado = st.sidebar.selectbox("Selecione o produto:", produtos)

# Filtra pela loja
vendas_filtradas = vendas[vendas["Loja"] == loja_selecionada]

# Filtra pelo produto, se não for todos
if produto_selecionado != "Todos os produtos":
    vendas_filtradas = vendas_filtradas[vendas_filtradas["Produto"] == produto_selecionado]

# Funcionalidade extra: filtro por faixa de faturamento
faturamento_minimo = int(vendas_filtradas["Faturamento"].min())
faturamento_maximo = int(vendas_filtradas["Faturamento"].max())

if faturamento_minimo < faturamento_maximo:
    faixa_faturamento = st.sidebar.slider(
        "Filtrar por faixa de faturamento:",
        min_value=faturamento_minimo,
        max_value=faturamento_maximo,
        value=(faturamento_minimo, faturamento_maximo)
    )

    vendas_filtradas = vendas_filtradas[
        (vendas_filtradas["Faturamento"] >= faixa_faturamento[0]) &
        (vendas_filtradas["Faturamento"] <= faixa_faturamento[1])
    ]
else:
    st.sidebar.write(f"Faturamento único: R$ {faturamento_minimo:,.2f}")

# Indicadores principais
faturamento_total = vendas_filtradas["Faturamento"].sum()
quantidade_total = vendas_filtradas["Quantidade"].sum()
total_registros = len(vendas_filtradas)

st.subheader("Indicadores gerais")

col1, col2, col3 = st.columns(3)

col1.metric("Faturamento filtrado", f"R$ {faturamento_total:,.2f}")
col2.metric("Itens vendidos", int(quantidade_total))
col3.metric("Registros encontrados", total_registros)

# Abas
aba_dados, aba_graficos, aba_resumo = st.tabs(
    ["Base filtrada", "Visualizações", "Resumo e ranking"]
)

with aba_dados:
    st.subheader("Dados filtrados")
    st.write(f"Loja selecionada: **{loja_selecionada}**")
    st.write(f"Produto selecionado: **{produto_selecionado}**")
    st.dataframe(vendas_filtradas)

with aba_graficos:
    st.subheader("Gráficos de análise")

    # Gráfico de barras: faturamento por produto dentro da loja
    faturamento_por_produto = (
        vendas_filtradas
        .groupby("Produto")["Faturamento"]
        .sum()
        .reset_index()
        .sort_values(by="Faturamento", ascending=False)
    )

    grafico_barras = px.bar(
        faturamento_por_produto,
        x="Produto",
        y="Faturamento",
        title=f"Faturamento por produto - {loja_selecionada}",
        text="Faturamento"
    )

    st.plotly_chart(grafico_barras, use_container_width=True)

    # Gráfico de pizza
    grafico_pizza = px.pie(
        faturamento_por_produto,
        names="Produto",
        values="Faturamento",
        title=f"Participação dos produtos no faturamento - {loja_selecionada}"
    )

    st.plotly_chart(grafico_pizza, use_container_width=True)

with aba_resumo:
    st.subheader("Resumo da seleção")

    if produto_selecionado == "Todos os produtos":
        st.info(
            f"Na loja {loja_selecionada}, considerando a faixa de faturamento selecionada, "
            f"o faturamento total foi de R$ {faturamento_total:,.2f}."
        )
    else:
        st.info(
            f"Na loja {loja_selecionada}, o produto {produto_selecionado}, dentro da faixa selecionada, "
            f"teve faturamento total de R$ {faturamento_total:,.2f}."
        )

    st.subheader("Ranking de produtos da loja")

    ranking_produtos = (
        vendas[vendas["Loja"] == loja_selecionada]
        .groupby("Produto")[["Quantidade", "Faturamento"]]
        .sum()
        .reset_index()
        .sort_values(by="Faturamento", ascending=False)
    )

    st.dataframe(ranking_produtos)