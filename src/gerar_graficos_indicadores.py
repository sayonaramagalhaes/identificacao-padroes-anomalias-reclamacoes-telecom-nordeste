from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


ANALYSIS_DIR = Path("data/processed/analises")
FIGURES_DIR = ANALYSIS_DIR / "figuras"


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    state = pd.read_csv(ANALYSIS_DIR / "indicadores_por_estado.csv")
    state = state.sort_values("participacao_percentual")
    plt.figure(figsize=(10, 6))
    axes = sns.barplot(data=state, x="participacao_percentual", y="UF", color="#1769aa")
    axes.set_title("Participação dos estados nas solicitações")
    axes.set_xlabel("Participação (%)")
    axes.set_ylabel("Estado")
    for bar, value in zip(axes.patches, state["participacao_percentual"]):
        axes.text(value + 0.3, bar.get_y() + bar.get_height() / 2, f"{value:.1f}%", va="center")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "participacao_por_estado.png", dpi=150)
    plt.close()

    problem = pd.read_csv(ANALYSIS_DIR / "indicadores_por_problema.csv")
    problem["tipo_problema"] = problem["tipo_problema"].str.replace("reclamacoes_", "", regex=False)
    problem["tipo_problema"] = problem["tipo_problema"].str.replace("_", " ", regex=False).str.title()
    plt.figure(figsize=(9, 5))
    axes = sns.barplot(data=problem, x="participacao_percentual", y="tipo_problema", color="#e07a5f")
    axes.set_title("Composição dos problemas identificados")
    axes.set_xlabel("Participação (%)")
    axes.set_ylabel("Tipo de problema")
    for bar, value in zip(axes.patches, problem["participacao_percentual"]):
        axes.text(value + 0.4, bar.get_y() + bar.get_height() / 2, f"{value:.1f}%", va="center")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "composicao_por_problema.png", dpi=150)
    plt.close()

    monthly = pd.read_csv(ANALYSIS_DIR / "indicadores_mensais.csv")
    monthly["periodo"] = pd.PeriodIndex(monthly["AnoMês"], freq="M").to_timestamp()
    plt.figure(figsize=(13, 5))
    sns.lineplot(
        data=monthly,
        x="periodo",
        y="variacao_mensal_percentual",
        color="#3a9d8f",
        linewidth=1.7,
    )
    plt.axhline(0, color="#444444", linewidth=0.8)
    plt.title("Variação mensal das solicitações")
    plt.xlabel("Mês")
    plt.ylabel("Variação (%)")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "variacao_mensal.png", dpi=150)
    plt.close()

    city = pd.read_csv(ANALYSIS_DIR / "indicadores_top_100_municipios.csv").head(10)
    city = city.sort_values("SOLICITAÇÕES")
    city["municipio"] = city["Cidade"] + " (" + city["UF"] + ")"
    plt.figure(figsize=(11, 6))
    sns.barplot(data=city, x="SOLICITAÇÕES", y="municipio", color="#8c6bb1")
    plt.title("Top 10 municípios por volume de solicitações")
    plt.xlabel("Solicitações")
    plt.ylabel("Município")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "top_10_municipios.png", dpi=150)
    plt.close()

    print(f"Gráficos de indicadores salvos em: {FIGURES_DIR}")


if __name__ == "__main__":
    main()