from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


INPUT_FILE = Path("data/processed/reclamacoes_ne_mensal.csv")
ANALYSIS_DIR = Path("data/processed/analises")
FIGURES_DIR = ANALYSIS_DIR / "figuras"
PROBLEM_COLUMNS = [
    "reclamacoes_lentidao",
    "reclamacoes_queda",
    "reclamacoes_interrupcao",
]
SERVICE_LABELS = {
    "SMP_Pré": "Telefonia móvel pré-paga",
    "SMP_Pós": "Telefonia móvel pós-paga",
    "SCM": "Internet fixa / banda larga",
    "STFC": "Telefonia fixa",
    "SeAC": "TV por assinatura",
    "Outros": "Serviços não detalhados na base",
}


def save_tables(data: pd.DataFrame) -> None:
    totals = data["SOLICITAÇÕES"].sum()
    by_state = (
        data.groupby("UF", as_index=False)[["SOLICITAÇÕES"] + PROBLEM_COLUMNS]
        .sum()
        .sort_values("SOLICITAÇÕES", ascending=False)
    )
    by_state["participacao"] = by_state["SOLICITAÇÕES"] / totals
    by_state.to_csv(ANALYSIS_DIR / "resumo_por_estado.csv", index=False, encoding="utf-8-sig")

    by_service = (
        data.groupby("Serviço", as_index=False)[["SOLICITAÇÕES"] + PROBLEM_COLUMNS]
        .sum()
        .sort_values("SOLICITAÇÕES", ascending=False)
    )
    by_service.to_csv(ANALYSIS_DIR / "resumo_por_servico.csv", index=False, encoding="utf-8-sig")

    by_month = (
        data.groupby("AnoMês", as_index=False)[["SOLICITAÇÕES"] + PROBLEM_COLUMNS]
        .sum()
        .sort_values("AnoMês")
    )
    by_month.to_csv(ANALYSIS_DIR / "resumo_mensal.csv", index=False, encoding="utf-8-sig")

    by_city = (
        data.groupby(["UF", "CO_MUNICIPIO", "Cidade"], as_index=False)[["SOLICITAÇÕES"] + PROBLEM_COLUMNS]
        .sum()
        .sort_values("SOLICITAÇÕES", ascending=False)
    )
    by_city.head(100).to_csv(ANALYSIS_DIR / "top_100_municipios.csv", index=False, encoding="utf-8-sig")


def save_figures(data: pd.DataFrame) -> None:
    sns.set_theme(style="whitegrid", palette="deep")

    monthly = data.groupby("AnoMês", as_index=False)["SOLICITAÇÕES"].sum()
    monthly["periodo"] = pd.PeriodIndex(monthly["AnoMês"], freq="M").to_timestamp()
    plt.figure(figsize=(12, 5))
    sns.lineplot(data=monthly, x="periodo", y="SOLICITAÇÕES", color="#1769aa", linewidth=2)
    plt.title("Evolução mensal das reclamações no Nordeste")
    plt.xlabel("Mês")
    plt.ylabel("Solicitações")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "evolucao_mensal.png", dpi=150)
    plt.close()

    by_state = data.groupby("UF", as_index=False)["SOLICITAÇÕES"].sum().sort_values("SOLICITAÇÕES")
    plt.figure(figsize=(9, 5))
    sns.barplot(data=by_state, x="SOLICITAÇÕES", y="UF", color="#e07a5f")
    plt.title("Reclamações por estado")
    plt.xlabel("Solicitações")
    plt.ylabel("Estado")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "reclamacoes_por_estado.png", dpi=150)
    plt.close()

    by_service = data.groupby("Serviço", as_index=False)["SOLICITAÇÕES"].sum().sort_values("SOLICITAÇÕES", ascending=False)
    plt.figure(figsize=(10, 6))
    sns.barplot(data=by_service.head(15), x="SOLICITAÇÕES", y="Serviço", color="#3a9d8f")
    plt.title("Principais serviços por volume de reclamações")
    plt.xlabel("Solicitações")
    plt.ylabel("Serviço")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "reclamacoes_por_servico.png", dpi=150)
    plt.close()

    service_chart = by_service.copy()
    service_chart["rotulo"] = service_chart["Serviço"].map(SERVICE_LABELS).fillna(service_chart["Serviço"])
    plt.figure(figsize=(11, 6))
    axes = sns.barplot(data=service_chart, x="SOLICITAÇÕES", y="rotulo", color="#3a9d8f")
    axes.set_title("Reclamações por serviço")
    axes.set_xlabel("Solicitações")
    axes.set_ylabel("Categoria do serviço")
    for bar, (_, row) in zip(axes.patches, service_chart.iterrows()):
        axes.annotate(
            row["Serviço"],
            (bar.get_width(), bar.get_y() + bar.get_height() / 2),
            xytext=(5, 0),
            textcoords="offset points",
            va="center",
        )
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "reclamacoes_por_servico_com_legenda.png", dpi=150)
    plt.close()

    figure, axis = plt.subplots(figsize=(12, 5.5))
    axis.axis("off")
    legend_text = [
        f"{service}: {description}"
        for service, description in SERVICE_LABELS.items()
    ]
    axis.text(
        0.02,
        0.95,
        "Legenda dos serviços",
        fontsize=18,
        fontweight="bold",
        va="top",
    )
    axis.text(
        0.04,
        0.82,
        "\n\n".join(legend_text),
        fontsize=13,
        va="top",
        linespacing=1.5,
    )
    figure.tight_layout()
    figure.savefig(FIGURES_DIR / "legenda_servicos.png", dpi=150, bbox_inches="tight")
    plt.close(figure)

    heatmap_data = data.pivot_table(index="UF", columns="AnoMês", values="SOLICITAÇÕES", aggfunc="sum")
    plt.figure(figsize=(16, 5))
    sns.heatmap(heatmap_data, cmap="YlOrRd", cbar_kws={"label": "Solicitações"})
    plt.title("Intensidade mensal de reclamações por estado")
    plt.xlabel("Mês")
    plt.ylabel("Estado")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "mapa_calor_estado_mes.png", dpi=150)
    plt.close()


def main() -> None:
    ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    data = pd.read_csv(INPUT_FILE, encoding="utf-8-sig")
    save_tables(data)
    save_figures(data)
    print(f"Análises salvas em: {ANALYSIS_DIR}")
    print(f"Total de solicitações: {data['SOLICITAÇÕES'].sum():,}")


if __name__ == "__main__":
    main()