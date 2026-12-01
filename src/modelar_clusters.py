from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.cluster import DBSCAN, KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import davies_bouldin_score, silhouette_score
from sklearn.preprocessing import StandardScaler


INPUT_FILE = Path("data/processed/reclamacoes_ne_mensal.csv")
OUTPUT_DIR = Path("data/processed/analises/modelos")
FIGURES_DIR = OUTPUT_DIR / "figuras"
PROBLEM_COLUMNS = [
    "reclamacoes_lentidao",
    "reclamacoes_queda",
    "reclamacoes_interrupcao",
]


def build_features(data: pd.DataFrame) -> pd.DataFrame:
    grouped = data.groupby(["UF", "CO_MUNICIPIO", "Cidade"], as_index=False)
    features = grouped["SOLICITAÇÕES"].agg(
        total_solicitacoes="sum",
        media_mensal="mean",
        desvio_mensal="std",
        meses_observados="nunique",
    )
    problem_totals = grouped[PROBLEM_COLUMNS].sum().reset_index()
    features = features.merge(problem_totals, on=["UF", "CO_MUNICIPIO", "Cidade"])

    service_totals = data.pivot_table(
        index=["UF", "CO_MUNICIPIO", "Cidade"],
        columns="Serviço",
        values="SOLICITAÇÕES",
        aggfunc="sum",
        fill_value=0,
    ).reset_index()
    service_totals.columns = [
        column if isinstance(column, str) else f"servico_{column}"
        for column in service_totals.columns
    ]
    features = features.merge(service_totals, on=["UF", "CO_MUNICIPIO", "Cidade"])

    features["log_total_solicitacoes"] = np.log1p(features["total_solicitacoes"])
    features["coeficiente_variacao"] = (
        features["desvio_mensal"] / features["media_mensal"].replace(0, 1)
    )
    for column in PROBLEM_COLUMNS:
        features[f"taxa_{column}"] = features[column] / features["total_solicitacoes"]
    service_columns = [
        column
        for column in service_totals.columns
        if column not in ["UF", "CO_MUNICIPIO", "Cidade"]
    ]
    for column in service_columns:
        features[f"participacao_servico_{column}"] = (
            features[column] / features["total_solicitacoes"]
        )
    return features.fillna(0)


def evaluate_kmeans(scaled: pd.DataFrame) -> tuple[KMeans, pd.DataFrame]:
    results = []
    best_model = None
    best_score = float("-inf")
    for clusters in range(2, 9):
        model = KMeans(n_clusters=clusters, random_state=42, n_init=20)
        labels = model.fit_predict(scaled)
        silhouette = silhouette_score(scaled, labels)
        davies_bouldin = davies_bouldin_score(scaled, labels)
        results.append(
            {
                "modelo": "KMeans",
                "parametro": clusters,
                "silhouette": silhouette,
                "davies_bouldin": davies_bouldin,
                "ruido_percentual": 0,
            }
        )
        if silhouette > best_score:
            best_score = silhouette
            best_model = model
    return best_model, pd.DataFrame(results)


def evaluate_dbscan(model_space: pd.DataFrame) -> tuple[DBSCAN, pd.DataFrame]:
    results = []
    best_model = None
    best_score = float("-inf")
    for eps in (0.4, 0.6, 0.8, 1.0, 1.2, 1.5, 2.0):
        for min_samples in (5, 10):
            model = DBSCAN(eps=eps, min_samples=min_samples)
            labels = model.fit_predict(model_space)
            valid = labels != -1
            clusters = set(labels[valid])
            score = float("nan")
            davies_bouldin = float("nan")
            if len(clusters) >= 2 and valid.sum() > len(clusters):
                score = silhouette_score(model_space[valid], labels[valid])
                davies_bouldin = davies_bouldin_score(model_space[valid], labels[valid])
            noise_percent = (labels == -1).mean() * 100
            results.append(
                {
                    "modelo": "DBSCAN",
                    "parametro": f"eps={eps};min_samples={min_samples}",
                    "silhouette": score,
                    "davies_bouldin": davies_bouldin,
                    "ruido_percentual": noise_percent,
                    "clusters": len(clusters),
                }
            )
            if pd.notna(score) and noise_percent <= 30 and score > best_score:
                best_score = score
                best_model = model
    if best_model is None:
        raise ValueError("Nenhuma configuração do DBSCAN formou grupos com até 30% de ruído.")
    return best_model, pd.DataFrame(results)


def save_plot(features: pd.DataFrame, scaled: pd.DataFrame, kmeans: KMeans, dbscan: DBSCAN) -> None:
    pca = PCA(n_components=2, random_state=42)
    components = pca.fit_transform(scaled)
    projection = pd.DataFrame(components, columns=["componente_1", "componente_2"])
    projection["KMeans"] = kmeans.labels_.astype(str)
    projection["DBSCAN"] = dbscan.labels_.astype(str)

    figure, axes = plt.subplots(1, 2, figsize=(14, 5))
    sns.scatterplot(data=projection, x="componente_1", y="componente_2", hue="KMeans", ax=axes[0], palette="tab10", s=45)
    axes[0].set_title("K-Means")
    sns.scatterplot(data=projection, x="componente_1", y="componente_2", hue="DBSCAN", ax=axes[1], palette="tab10", s=45)
    axes[1].set_title("DBSCAN (-1 = ruído)")
    figure.suptitle("Projeção PCA dos perfis municipais")
    figure.tight_layout()
    figure.savefig(FIGURES_DIR / "comparacao_clusters_pca.png", dpi=150)
    plt.close(figure)

    profile = features.copy()
    profile["grupo"] = kmeans.labels_
    profile.groupby("grupo")[PROBLEM_COLUMNS + ["total_solicitacoes"]].mean().to_csv(
        OUTPUT_DIR / "perfil_medio_clusters.csv", encoding="utf-8-sig"
    )


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    data = pd.read_csv(INPUT_FILE, encoding="utf-8-sig")
    features = build_features(data)
    feature_columns = [
        "log_total_solicitacoes",
        "coeficiente_variacao",
        "taxa_reclamacoes_lentidao",
        "taxa_reclamacoes_queda",
        "taxa_reclamacoes_interrupcao",
    ] + [
        column
        for column in features.columns
        if column.startswith("participacao_servico_")
    ]
    scaler = StandardScaler()
    scaled = scaler.fit_transform(features[feature_columns])

    kmeans, kmeans_metrics = evaluate_kmeans(scaled)
    pca = PCA(n_components=5, random_state=42)
    dbscan_space = pca.fit_transform(scaled)
    explained_variance = pca.explained_variance_ratio_ * 100
    print("Variância explicada pelos cinco componentes: " + ", ".join(f"{value:.2f}%" for value in explained_variance))
    dbscan, dbscan_metrics = evaluate_dbscan(dbscan_space)
    metrics = pd.concat([kmeans_metrics, dbscan_metrics], ignore_index=True)
    metrics.to_csv(OUTPUT_DIR / "metricas_modelos.csv", index=False, encoding="utf-8-sig")

    features["grupo_kmeans"] = kmeans.labels_
    features["grupo_dbscan"] = dbscan.labels_
    features.to_csv(OUTPUT_DIR / "municipios_com_grupos.csv", index=False, encoding="utf-8-sig")
    features[features["grupo_dbscan"] == -1].to_csv(
        OUTPUT_DIR / "municipios_anomalos_dbscan.csv", index=False, encoding="utf-8-sig"
    )
    save_plot(features, scaled, kmeans, dbscan)

    best_kmeans = kmeans_metrics.loc[kmeans_metrics["silhouette"].idxmax()]
    best_dbscan = dbscan_metrics.loc[dbscan_metrics["silhouette"].idxmax()]
    print(f"Modelos salvos em: {OUTPUT_DIR}")
    print(f"Melhor K-Means: {int(best_kmeans['parametro'])} grupos, silhouette={best_kmeans['silhouette']:.4f}")
    print(f"Melhor DBSCAN: {best_dbscan['parametro']}, silhouette={best_dbscan['silhouette']:.4f}")
    print(f"Municípios anômalos pelo DBSCAN: {(features['grupo_dbscan'] == -1).sum()}")


if __name__ == "__main__":
    main()