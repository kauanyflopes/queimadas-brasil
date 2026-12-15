# Queimadas no Brasil: plataforma de dados de ponta a ponta

**Dashboard no ar:** https://queimadas-brasil-kcgjjrnwstlagdqwdd7ruj.streamlit.app/

Coleta diária dos focos de calor do [INPE (Programa Queimadas)](https://data.inpe.br/queimadas/), limpeza reprodutível, análise e dashboard.

## Como rodar
```bash
pip install -r requirements.txt
python scripts/coletar.py      # DIAS=90 para um histórico maior
python scripts/limpar.py
jupyter nbconvert --to notebook --execute --inplace notebooks/analise.ipynb
streamlit run app.py
```

## Estrutura
- `scripts/`: coleta e limpeza
- `notebooks/analise.ipynb`: 5 perguntas respondidas
- `app.py`: dashboard
- `data/raw/`: CSVs originais compactados; `data/processed/`: base limpa
- `.github/workflows/coleta.yml`: agendamento diário

## Dicionário de dados (`data/processed/focos.csv.gz`)
| Coluna | Descrição |
|---|---|
| id | identificador da detecção |
| lat, lon | coordenadas em graus decimais |
| data_hora_gmt | momento da passagem do satélite (GMT) |
| data, hora | data e hora no horário de Brasília (GMT-3) |
| satelite | satélite que detectou |
| municipio, estado | localização |
| bioma | bioma; "Não informado" se vazio |
| numero_dias_sem_chuva | dias sem chuva até a detecção |
| precipitacao | precipitação (mm) |
| risco_fogo | risco de fogo previsto, de 0 a 1 |
| frp | potência radiativa do fogo (MW) |

## Decisões de limpeza
- `-999` vira valor ausente.
- Duplicatas removidas pelo `id`.
- Linhas sem data ou coordenada são descartadas.
- Nomes de município e estado padronizados.
- `frp` ausente é mantido: alguns satélites não informam.

## Limitações
- Uma detecção não é um incêndio: o mesmo fogo pode ser visto várias vezes e por vários satélites. Para comparar anos, o INPE usa o satélite de referência.
- A análise cobre apenas a janela coletada.
