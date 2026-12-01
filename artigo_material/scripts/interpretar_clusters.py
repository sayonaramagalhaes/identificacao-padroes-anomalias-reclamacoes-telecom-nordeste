from pathlib import Path

import pandas as pd


MODEL_DIR = Path("data/processed/analises/modelos")
PROBLEM_COLUMNS = [
    "reclamacoes_lentidao",
    "reclamacoes_queda",
    "reclamacoes_interrupcao",
]


def main() -> None:
    data = pd.read_csv(MODEL_DIR / "municipios_com_grupos.csv", encoding="utf-8-sig")
    for column in PROBLEM_COLUMNS:
        data[f"taxa_{column}"] = data[column] / data["total_solicitacoes"]

    service_columns = [
        column
        for column in data.columns
        if column.startswith("participacao_servico_")
    ]
    profile_columns = [
        "total_solicitacoes",
        "media_mensal",
        "coeficiente_variacao",
        *[f"taxa_{column}" for column in PROBLEM_COLUMNS],
        *service_columns,
    ]

    kmeans_profile = data.groupby("grupo_kmeans")[profile_columns].mean()
    kmeans_size = data["grupo_kmeans"].value_counts().rename("municipios")
    kmeans_profile.insert(0, "municipios", kmeans_size)
    kmeans_profile.to_csv(MODEL_DIR / "perfil_relativo_kmeans.csv", encoding="utf-8-sig")

    dbscan_profile = data.groupby("grupo_dbscan")[profile_columns].mean()
    dbscan_size = data["grupo_dbscan"].value_counts().rename("municipios")
    dbscan_profile.insert(0, "municipios", dbscan_size)
    dbscan_profile.to_csv(MODEL_DIR / "perfil_relativo_dbscan.csv", encoding="utf-8-sig")

    anomaly_ranking = data[data["grupo_dbscan"] == -1].copy()
    anomaly_ranking["pontuacao_volume"] = anomaly_ranking["log_total_solicitacoes"]
    anomaly_ranking = anomaly_ranking.sort_values("pontuacao_volume", ascending=False)
    anomaly_ranking[
        [
            "UF",
            "CO_MUNICIPIO",
            "Cidade",
            "total_solicitacoes",
            *[f"taxa_{column}" for column in PROBLEM_COLUMNS],
            "grupo_kmeans",
        ]
    ].head(100).to_csv(MODEL_DIR / "ranking_anomalias_interpretavel.csv", index=False, encoding="utf-8-sig")

    print(f"Perfis interpretáveis salvos em: {MODEL_DIR}")
    print(f"Municípios analisados: {len(data):,}")
    print(f"Municípios DBSCAN classificados como ruído: {(data['grupo_dbscan'] == -1).sum():,}")


if __name__ == "__main__":
    main()