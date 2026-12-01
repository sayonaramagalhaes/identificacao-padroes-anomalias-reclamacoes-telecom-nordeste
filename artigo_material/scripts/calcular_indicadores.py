from pathlib import Path

import pandas as pd


INPUT_FILE = Path("data/processed/reclamacoes_ne_mensal.csv")
OUTPUT_DIR = Path("data/processed/analises")
PROBLEM_COLUMNS = [
    "reclamacoes_lentidao",
    "reclamacoes_queda",
    "reclamacoes_interrupcao",
]


def add_share(data: pd.DataFrame, column: str) -> pd.DataFrame:
    data = data.copy()
    total = data["SOLICITAÇÕES"].sum()
    data["participacao"] = data["SOLICITAÇÕES"] / total
    data["participacao_percentual"] = data["participacao"] * 100
    return data


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    data = pd.read_csv(INPUT_FILE, encoding="utf-8-sig")

    state = data.groupby("UF", as_index=False)[["SOLICITAÇÕES"] + PROBLEM_COLUMNS].sum()
    add_share(state, "UF").sort_values("SOLICITAÇÕES", ascending=False).to_csv(
        OUTPUT_DIR / "indicadores_por_estado.csv", index=False, encoding="utf-8-sig"
    )

    service = data.groupby("Serviço", as_index=False)[["SOLICITAÇÕES"] + PROBLEM_COLUMNS].sum()
    add_share(service, "Serviço").sort_values("SOLICITAÇÕES", ascending=False).to_csv(
        OUTPUT_DIR / "indicadores_por_servico.csv", index=False, encoding="utf-8-sig"
    )

    monthly = data.groupby("AnoMês", as_index=False)[["SOLICITAÇÕES"] + PROBLEM_COLUMNS].sum()
    monthly = monthly.sort_values("AnoMês")
    monthly["variacao_mensal_percentual"] = monthly["SOLICITAÇÕES"].pct_change() * 100
    monthly["media_movel_3_meses"] = monthly["SOLICITAÇÕES"].rolling(3).mean()
    monthly.to_csv(OUTPUT_DIR / "indicadores_mensais.csv", index=False, encoding="utf-8-sig")

    city = data.groupby(["UF", "CO_MUNICIPIO", "Cidade"], as_index=False)[
        ["SOLICITAÇÕES"] + PROBLEM_COLUMNS
    ].sum()
    add_share(city, "Cidade").sort_values("SOLICITAÇÕES", ascending=False).head(100).to_csv(
        OUTPUT_DIR / "indicadores_top_100_municipios.csv", index=False, encoding="utf-8-sig"
    )

    problem_totals = data[PROBLEM_COLUMNS].sum().rename("quantidade").reset_index()
    problem_totals = problem_totals.rename(columns={"index": "tipo_problema"})
    problem_total = problem_totals["quantidade"].sum()
    problem_totals["participacao_percentual"] = problem_totals["quantidade"] / problem_total * 100
    problem_totals.sort_values("quantidade", ascending=False).to_csv(
        OUTPUT_DIR / "indicadores_por_problema.csv", index=False, encoding="utf-8-sig"
    )

    highest_month = monthly.loc[monthly["SOLICITAÇÕES"].idxmax()]
    lowest_month = monthly.loc[monthly["SOLICITAÇÕES"].idxmin()]
    print(f"Indicadores salvos em: {OUTPUT_DIR}")
    print(f"Maior volume mensal: {highest_month['AnoMês']} ({highest_month['SOLICITAÇÕES']:,})")
    print(f"Menor volume mensal: {lowest_month['AnoMês']} ({lowest_month['SOLICITAÇÕES']:,})")
    print(f"Maior variação mensal: {monthly['variacao_mensal_percentual'].max():.2f}%")


if __name__ == "__main__":
    main()