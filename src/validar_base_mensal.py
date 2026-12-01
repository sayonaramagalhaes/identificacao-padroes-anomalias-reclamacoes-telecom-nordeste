from pathlib import Path

import pandas as pd


INPUT_FILE = Path("data/processed/reclamacoes_ne_mensal.csv")
KEY_COLUMNS = ["UF", "CO_MUNICIPIO", "Cidade", "AnoMês", "Serviço"]
NUMERIC_COLUMNS = [
    "SOLICITAÇÕES",
    "reclamacoes_lentidao",
    "reclamacoes_queda",
    "reclamacoes_interrupcao",
]
EXPECTED_COLUMNS = KEY_COLUMNS + NUMERIC_COLUMNS
NORTHEAST_STATES = {"AL", "BA", "CE", "MA", "PB", "PE", "PI", "RN", "SE"}


def main() -> None:
    data = pd.read_csv(INPUT_FILE, encoding="utf-8-sig")
    missing_columns = sorted(set(EXPECTED_COLUMNS) - set(data.columns))
    if missing_columns:
        raise ValueError(f"Colunas ausentes: {missing_columns}")

    duplicate_rows = int(data.duplicated(KEY_COLUMNS).sum())
    null_counts = data[EXPECTED_COLUMNS].isna().sum()
    negative_counts = (data[NUMERIC_COLUMNS] < 0).sum()
    invalid_states = sorted(set(data["UF"].dropna()) - NORTHEAST_STATES)
    invalid_periods = int(pd.to_datetime(data["AnoMês"], format="%Y-%m", errors="coerce").isna().sum())

    print(f"Registros: {len(data):,}")
    print(f"Colunas: {len(data.columns)}")
    print(f"Duplicidades na chave: {duplicate_rows:,}")
    print(f"Estados inválidos: {invalid_states or 'nenhum'}")
    print(f"Períodos inválidos: {invalid_periods:,}")
    print("Nulos por coluna:")
    print(null_counts[null_counts > 0].to_string() or "nenhum")
    print("Valores negativos por coluna:")
    print(negative_counts[negative_counts > 0].to_string() or "nenhum")
    print(f"Período: {data['AnoMês'].min()} a {data['AnoMês'].max()}")

    if duplicate_rows or invalid_states or invalid_periods or negative_counts.any():
        raise ValueError("A validação encontrou inconsistências críticas na base.")

    print("Validação concluída sem inconsistências críticas.")


if __name__ == "__main__":
    main()