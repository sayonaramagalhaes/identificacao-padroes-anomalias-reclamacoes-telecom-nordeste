from pathlib import Path
from zipfile import ZipFile

import pandas as pd


ZIP_FILE = Path("acessos_telefonia_movel.zip")
OUTPUT_FILE = Path("acessos_resumo.csv")
FILES = [
    "Acessos_Telefonia_Movel_2024_2S.csv",
    "Acessos_Telefonia_Movel_2025_1S.csv",
    "Acessos_Telefonia_Movel_2025_2S.csv",
    "Acessos_Telefonia_Movel_2026_1S.csv",
]
NORTHEAST_STATES = {"AL", "BA", "CE", "MA", "PB", "PE", "PI", "RN", "SE"}
START_MONTH = "2024-09"
END_MONTH = "2026-08"
CHUNK_SIZE = 500_000
USECOLS = [
    "Ano",
    "Mês",
    "UF",
    "Código IBGE Município",
    "Modalidade de Cobrança",
    "Acessos",
]


def read_file(archive: ZipFile, filename: str) -> pd.DataFrame:
    groups: list[pd.DataFrame] = []
    with archive.open(filename) as stream:
        for chunk in pd.read_csv(
            stream,
            sep=";",
            encoding="utf-8-sig",
            usecols=USECOLS,
            dtype={
                "Ano": "int64",
                "Mês": "int64",
                "UF": "string",
                "Código IBGE Município": "string",
                "Modalidade de Cobrança": "string",
            },
            chunksize=CHUNK_SIZE,
            low_memory=False,
        ):
            chunk["mes"] = (
                chunk["Ano"].astype(str)
                + "-"
                + chunk["Mês"].astype(str).str.zfill(2)
            )
            chunk = chunk[
                chunk["UF"].isin(NORTHEAST_STATES)
                & chunk["mes"].between(START_MONTH, END_MONTH)
                & chunk["Modalidade de Cobrança"].isin(["Pré-pago", "Pós-pago"])
            ].copy()
            if chunk.empty:
                continue

            chunk["Acessos"] = pd.to_numeric(chunk["Acessos"], errors="coerce").fillna(0)
            groups.append(
                chunk.groupby(
                    ["mes", "UF", "Código IBGE Município", "Modalidade de Cobrança"],
                    as_index=False,
                    dropna=False,
                )["Acessos"].sum()
            )

    return pd.concat(groups, ignore_index=True)


def main() -> None:
    with ZipFile(ZIP_FILE) as archive:
        parts = [read_file(archive, filename) for filename in FILES]

    summary = (
        pd.concat(parts, ignore_index=True)
        .groupby(
            ["mes", "UF", "Código IBGE Município", "Modalidade de Cobrança"],
            as_index=False,
            dropna=False,
        )["Acessos"]
        .sum()
        .rename(
            columns={
                "Código IBGE Município": "codigo_ibge_municipio",
                "Modalidade de Cobrança": "modalidade_cobranca",
                "Acessos": "acessos",
            }
        )
        .sort_values(["mes", "UF", "codigo_ibge_municipio", "modalidade_cobranca"])
    )
    summary.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")
    print(f"Arquivo criado: {OUTPUT_FILE}")
    print(f"Linhas: {len(summary):,}")
    print(f"Período: {summary['mes'].min()} a {summary['mes'].max()}")
    print(f"Municípios: {summary['codigo_ibge_municipio'].nunique():,}")


if __name__ == "__main__":
    main()