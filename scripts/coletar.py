"""Baixa os CSVs diários de focos do INPE e versiona os brutos em data/raw/."""
import gzip
import os
import sys
from datetime import date, timedelta
from pathlib import Path

import requests

BASE = "https://dataserver-coids.inpe.br/queimadas/queimadas/focos/csv/diario/Brasil"
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
DIAS = int(os.getenv("DIAS", "30"))


def baixar(dia: date) -> bool:
    nome = f"focos_diario_br_{dia:%Y%m%d}.csv"
    resposta = requests.get(f"{BASE}/{nome}", timeout=60)
    if resposta.status_code == 404:
        print(f"ainda não publicado: {nome}")
        return False
    resposta.raise_for_status()
    # mtime=0: conteúdo igual gera arquivo igual (sem commit à toa)
    (RAW / f"{nome}.gz").write_bytes(gzip.compress(resposta.content, mtime=0))
    print(f"ok: {nome}")
    return True


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    hoje = date.today()
    baixados = 0
    for atraso in range(1, DIAS + 1):
        dia = hoje - timedelta(days=atraso)
        existe = (RAW / f"focos_diario_br_{dia:%Y%m%d}.csv.gz").exists()
        # os 3 últimos dias são rebaixados, pois o INPE pode revisar
        if existe and atraso > 3:
            continue
        baixados += baixar(dia)
    if not any(RAW.glob("*.csv.gz")):
        sys.exit("nenhum arquivo coletado")
    print(f"{baixados} arquivo(s) baixado(s)")


if __name__ == "__main__":
    main()
