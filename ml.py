"""Prevê a volatilidade (risco) da PETR3 nos próximos 5 pregões, sempre testando fora da amostra."""
import json
import urllib.request
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import TimeSeriesSplit

INICIO, FIM = "2010-01-01", "2026-11-30"  # período fixo: resultados reproduzíveis
H = 5  # horizonte em pregões
CACHE = Path("petr3_diario.csv")


def baixar():
    if CACHE.exists():
        return pd.read_csv(CACHE, index_col=0, parse_dates=True)
    seg = lambda d: int(pd.Timestamp(d, tz="UTC").timestamp())
    url = ("https://query1.finance.yahoo.com/v8/finance/chart/PETR3.SA"
           f"?period1={seg(INICIO)}&period2={seg(FIM) + 86400}&interval=1d")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.load(r)["chart"]["result"][0]
    q = res["indicators"]["quote"][0]
    df = pd.DataFrame({k: q[k] for k in ("open", "high", "low", "close", "volume")},
                      index=pd.to_datetime(res["timestamp"], unit="s").normalize())
    df.index.name = "data"
    # preço ajustado por dividendos e desdobramentos; máxima e mínima seguem o mesmo fator
    fator = pd.Series(res["indicators"]["adjclose"][0]["adjclose"], index=df.index) / df["close"]
    df[["open", "high", "low", "close"]] = df[["open", "high", "low", "close"]].mul(fator, axis=0)
    df = df.dropna()
    df = df[df["volume"] > 0]
    df.to_csv(CACHE)
    return df


def atributos(df):
    """Só usa informação disponível até o fechamento do próprio dia."""
    ret = np.log(df["close"]).diff()
    # volatilidade diária pela máxima e mínima (Parkinson)
    amp = np.sqrt(np.log(df["high"] / df["low"]) ** 2 / (4 * np.log(2)))
    log = lambda s: np.log(s + 1e-4)
    return pd.DataFrame({
        "vol_1": log(ret.abs()),
        "vol_5": log(ret.rolling(5).std()),
        "vol_22": log(ret.rolling(22).std()),
        "amp_1": log(amp),
        "amp_5": log(amp.rolling(5).mean()),
        "amp_22": log(amp.rolling(22).mean()),
        "queda": ret.clip(upper=0),
        "volume_rel": np.log(df["volume"] / df["volume"].rolling(22).mean()),
    })


def alvo(df):
    """Log da volatilidade realizada nos H pregões seguintes."""
    ret = np.log(df["close"]).diff()
    return np.log(ret.rolling(H).std().shift(-H) + 1e-4)


def main():
    df = baixar()
    base = atributos(df).assign(y=alvo(df)).replace([np.inf, -np.inf], np.nan).dropna()
    x, y = base.drop(columns="y"), base["y"]

    modelos = {"Regressão linear": LinearRegression(),
               "Random Forest": RandomForestRegressor(n_estimators=300, min_samples_leaf=40, random_state=42)}
    prev = {n: pd.Series(np.nan, index=x.index) for n in modelos}
    media = pd.Series(np.nan, index=x.index)
    # walk-forward; gap=H impede que o alvo do treino enxergue o período de teste
    for treino, teste in TimeSeriesSplit(n_splits=8, gap=H).split(x):
        for nome, m in modelos.items():
            m.fit(x.iloc[treino], y.iloc[treino])
            prev[nome].iloc[teste] = m.predict(x.iloc[teste])
        media.iloc[teste] = y.iloc[treino].mean()

    fora = media.notna()
    y = y[fora]
    referencias = {"Média histórica": media[fora], "Repetir a última semana": x["vol_5"][fora]}
    print(f"PETR3, teste fora da amostra: {y.index[0]:%Y-%m-%d} a {y.index[-1]:%Y-%m-%d} ({len(y)} pregões)")
    print(f"\n{'Previsão':26}{'R²':>7}{'Erro médio':>12}")
    for nome, p in {**referencias, **{n: s[fora] for n, s in prev.items()}}.items():
        print(f"{nome:26}{r2_score(y, p):>7.2f}{mean_absolute_error(y, p):>12.3f}")

    anual = lambda s: (np.exp(s) - 1e-4) * np.sqrt(252) * 100
    plt.figure(figsize=(10, 5))
    plt.plot(anual(y), label="Aconteceu", linewidth=0.8, color="#9aa7b8")
    plt.plot(anual(prev["Regressão linear"][fora]), label="Previsto (regressão linear)", linewidth=1, color="#0b2e5c")
    plt.yscale("log")
    plt.ylabel("volatilidade anualizada (%)")
    plt.title("PETR3: risco dos próximos 5 pregões, previsto x realizado (fora da amostra)")
    plt.legend()
    plt.tight_layout()
    plt.savefig("resultado.png", dpi=110)


if __name__ == "__main__":
    main()
