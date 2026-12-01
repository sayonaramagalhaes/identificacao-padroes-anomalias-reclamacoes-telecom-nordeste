from pathlib import Path

import pandas as pd


INPUT_FILE = Path("reclamacoes_contexto.csv")
OUTPUT_FILE = Path("data/processed/reclamacoes_ne_mensal.csv")
NORTHEAST_STATES = {"AL", "BA", "CE", "MA", "PB", "PE", "PI", "RN", "SE"}
CHUNK_SIZE = 250_000

USECOLS = [
    "AnoMês",
    "UF",
    "Cidade",
    "CO_MUNICIPIO",
    "Serviço",
    "Problema",
    "SOLICITAÇÕES",
]

PROBLEM_PATTERNS = {
    "reclamacoes_lentidao": "lentidão|velocidade reduzida",
    "reclamacoes_queda": "queda de conexão|linha muda|sem sinal",
    "reclamacoes_interrupcao": "interrupção do serviço|sem conexão",
}


def prepare_chunk(chunk: pd.DataFrame) -> pd.DataFrame:
    chunk = chunk[chunk["UF"].isin(NORTHEAST_STATES)].copy()
    if chunk.empty:
        return chunk

    chunk["AnoMês"] = pd.PeriodIndex(chunk["AnoMês"], freq="M").astype(str)
    problem = chunk["Problema"].fillna("").astype(str).str.lower()

    for column, pattern in PROBLEM_PATTERNS.items():
        chunk[column] = (
            problem.str.contains(pattern, regex=True, na=False).astype("int64")
            * chunk["SOLICITAÇÕES"]
        )

    return chunk


def main() -> None:
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    grouped_chunks: list[pd.DataFrame] = []

    for chunk in pd.read_csv(
        INPUT_FILE,
        sep=";",
        encoding="utf-8-sig",
        usecols=USECOLS,
        chunksize=CHUNK_SIZE,
        low_memory=False,
    ):
        prepared = prepare_chunk(chunk)
        if prepared.empty:
            continue

        grouped = (
            prepared.groupby(
                ["UF", "CO_MUNICIPIO", "Cidade", "AnoMês", "Serviço"],
                dropna=False,
                as_index=False,
            )[
                [
                    "SOLICITAÇÕES",
                    "reclamacoes_lentidao",
                    "reclamacoes_queda",
                    "reclamacoes_interrupcao",
                ]
            ]
            .sum()
        )
        grouped_chunks.append(grouped)

    monthly = (
        pd.concat(grouped_chunks, ignore_index=True)
        .groupby(
            ["UF", "CO_MUNICIPIO", "Cidade", "AnoMês", "Serviço"],
            dropna=False,
            as_index=False,
        )[
            [
                "SOLICITAÇÕES",
                "reclamacoes_lentidao",
                "reclamacoes_queda",
                "reclamacoes_interrupcao",
            ]
        ]
        .sum()
        .sort_values(["UF", "CO_MUNICIPIO", "AnoMês", "Serviço"])
    )

    monthly.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")
    print(f"Base criada: {OUTPUT_FILE}")
    print(f"Registros agregados: {len(monthly):,}")
    print(f"Estados: {monthly['UF'].nunique()}")
    print(f"Municípios: {monthly['CO_MUNICIPIO'].nunique():,}")
    print(f"Período: {monthly['AnoMês'].min()} a {monthly['AnoMês'].max()}")


if __name__ == "__main__":
    main()
