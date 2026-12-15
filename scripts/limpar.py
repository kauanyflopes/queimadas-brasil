"""Gera data/processed/focos.csv.gz a partir dos brutos. Reprodutível."""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
RAW = RAIZ / "data" / "raw"
SAIDA = RAIZ / "data" / "processed" / "focos.csv.gz"
COLUNAS = ["id", "lat", "lon", "data_hora_gmt", "satelite", "municipio", "estado",
           "bioma", "numero_dias_sem_chuva", "precipitacao", "risco_fogo", "frp"]


def limpar(df: pd.DataFrame) -> pd.DataFrame:
    df = df[COLUNAS].drop_duplicates(subset="id").copy()
    numericas = ["lat", "lon", "numero_dias_sem_chuva", "precipitacao", "risco_fogo", "frp"]
    for coluna in numericas:
        df[coluna] = pd.to_numeric(df[coluna], errors="coerce")
    # -999 é o código de "sem informação"
    df[numericas] = df[numericas].mask(df[numericas] == -999)
    df["data_hora_gmt"] = pd.to_datetime(df["data_hora_gmt"], errors="coerce")
    df = df.dropna(subset=["data_hora_gmt", "lat", "lon"])
    local = df["data_hora_gmt"] - pd.Timedelta(hours=3)
    df["data"] = local.dt.date
    df["hora"] = local.dt.hour
    for coluna in ["municipio", "estado"]:
        df[coluna] = df[coluna].str.strip().str.title()
    df["bioma"] = df["bioma"].fillna("Não informado")
    return df.sort_values(["data_hora_gmt", "id"]).reset_index(drop=True)


def main() -> None:
    arquivos = sorted(RAW.glob("*.csv.gz"))
    if not arquivos:
        raise SystemExit("rode scripts/coletar.py primeiro")
    bruto = pd.concat((pd.read_csv(a, skipinitialspace=True) for a in arquivos), ignore_index=True)
    limpo = limpar(bruto)
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    limpo.to_csv(SAIDA, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"{len(bruto)} linhas brutas -> {len(limpo)} limpas")


if __name__ == "__main__":
    main()
