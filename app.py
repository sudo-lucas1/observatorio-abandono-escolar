from flask import Flask, render_template, request
import pandas as pd
import plotly.express as px
import plotly.io as pio
from pathlib import Path

app = Flask(__name__, static_folder="public", static_url_path="")
DATA_FILE = Path(__file__).parent / "dados_dashboard.csv"


def carregar_dados():
    if not DATA_FILE.exists():
        return None

    df = pd.read_csv(DATA_FILE)
    for col in ["Ano", "INSE_MEDIA", "ABANDONO_FUN", "ABANDONO_MED"]:
        if col in df.columns:
            df[col] = pd.to_numeric(
                df[col].astype(str).str.replace(",", ".", regex=False),
                errors="coerce"
            )
    return df


def opcoes(df, coluna):
    if coluna not in df.columns:
        return []
    return sorted(df[coluna].dropna().astype(str).unique().tolist())


def grafico_vazio(titulo, mensagem):
    fig = px.scatter(title=titulo)
    fig.update_layout(
        template="plotly_white",
        margin=dict(l=25, r=20, t=55, b=25),
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        annotations=[dict(
            text=mensagem,
            x=0.5, y=0.5,
            xref="paper", yref="paper",
            showarrow=False,
            font=dict(size=13, color="#667085")
        )]
    )
    return fig


@app.route("/")
def inicio():
    df = carregar_dados()
    if df is None:
        return render_template("sem_dados.html")

    ano = request.args.get("ano", "Todos")
    etapa = request.args.get("etapa", "Ensino Médio")
    local = request.args.get("local", "Todos")
    grupo = request.args.get("grupo", "Todos")

    filtrado = df.copy()
    if ano != "Todos":
        filtrado = filtrado[filtrado["Ano"].astype("Int64").astype(str) == ano]
    if local != "Todos":
        filtrado = filtrado[filtrado["LOCALIZACAO"].astype(str) == local]
    if grupo != "Todos":
        filtrado = filtrado[filtrado["INSE_CLASSIFICACAO"].astype(str) == grupo]

    coluna = "ABANDONO_FUN" if etapa == "Ensino Fundamental" else "ABANDONO_MED"
    filtrado = filtrado.dropna(subset=[coluna]).copy()

    if filtrado.empty:
        taxa_display = "—"
        qtd_escolas = 0
        qtd_registros = 0
        mensagem_vazia = "Não há taxa disponível para esta seleção."
    else:
        taxa_display = f"{filtrado[coluna].mean():.2f}".replace(".", ",")
        qtd_escolas = filtrado["NO_ENTIDADE"].nunique()
        qtd_registros = len(filtrado)
        mensagem_vazia = "Não há dados para exibir com estes filtros."

    if not filtrado.empty:
        por_ano = filtrado.groupby("Ano", as_index=False)[coluna].mean()
        fig_ano = px.line(
            por_ano, x="Ano", y=coluna, markers=True,
            labels={"Ano": "Ano", coluna: "Taxa média de abandono (%)"},
            title="Evolução da taxa média de abandono"
        )
        por_inse = filtrado.groupby("INSE_CLASSIFICACAO", as_index=False)[coluna].mean()
        fig_inse = px.bar(
            por_inse, x="INSE_CLASSIFICACAO", y=coluna,
            labels={"INSE_CLASSIFICACAO": "Classificação INSE", coluna: "Taxa média (%)"},
            title="Abandono por classificação socioeconômica"
        )
        por_local = filtrado.groupby("LOCALIZACAO", as_index=False)[coluna].mean()
        fig_local = px.bar(
            por_local, x="LOCALIZACAO", y=coluna,
            labels={"LOCALIZACAO": "Localização", coluna: "Taxa média (%)"},
            title="Abandono por localização"
        )
        ranking = (
            filtrado.groupby("NO_ENTIDADE", as_index=False)[coluna]
            .mean().sort_values(coluna, ascending=False).head(10)
        )
        fig_rank = px.bar(
            ranking.sort_values(coluna), x=coluna, y="NO_ENTIDADE", orientation="h",
            labels={"NO_ENTIDADE": "Escola", coluna: "Taxa média (%)"},
            title="10 escolas com maiores taxas médias"
        )
    else:
        fig_ano = grafico_vazio("Evolução da taxa média de abandono", mensagem_vazia)
        fig_inse = grafico_vazio("Abandono por classificação socioeconômica", mensagem_vazia)
        fig_local = grafico_vazio("Abandono por localização", mensagem_vazia)
        fig_rank = grafico_vazio("10 escolas com maiores taxas médias", mensagem_vazia)

    for fig in [fig_ano, fig_inse, fig_local, fig_rank]:
        fig.update_layout(template="plotly_white", margin=dict(l=25, r=20, t=55, b=25))



    return render_template(
        "index.html",
        taxa=taxa_display,
        qtd_escolas=qtd_escolas,
        qtd_registros=qtd_registros,
        anos=["Todos"] + [str(int(x)) for x in sorted(df["Ano"].dropna().unique())],
        locais=["Todos"] + opcoes(df, "LOCALIZACAO"),
        grupos=["Todos"] + opcoes(df, "INSE_CLASSIFICACAO"),
        ano=ano, etapa=etapa, local=local, grupo=grupo,
        grafico_ano=pio.to_html(fig_ano, full_html=False, include_plotlyjs="cdn"),
        grafico_inse=pio.to_html(fig_inse, full_html=False, include_plotlyjs=False),
        grafico_local=pio.to_html(fig_local, full_html=False, include_plotlyjs=False),
        grafico_rank=pio.to_html(fig_rank, full_html=False, include_plotlyjs=False)
    )


if __name__ == "__main__":
    app.run(debug=True)