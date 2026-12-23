"""Prevê se o BTC fecha em alta no dia seguinte e compara com regras simples, sempre fora da amostra."""
import json
import time
import urllib.request
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

API = "https://data-api.binance.vision/api/v3/klines?symbol=BTCUSDT&interval=1d&limit=1000&startTime={}"
INICIO, FIM = "2018-01-01", "2026-11-30"  # período fixo: resultados reproduzíveis
TAXA = 0.001  # custo por troca de posição (0,1%)
CACHE = Path("btc_diario.csv")


def baixar():
    if CACHE.exists():
        return pd.read_csv(CACHE, index_col=0, parse_dates=True)
    ms = lambda d: int(pd.Timestamp(d, tz="UTC").timestamp() * 1000)
    linhas, t = [], ms(INICIO)
    while t <= ms(FIM):
        with urllib.request.urlopen(API.format(t), timeout=30) as r:
            lote = json.load(r)
        if not lote:
            break
        linhas += lote
        t = lote[-1][0] + 1
        time.sleep(0.2)
    df = pd.DataFrame([l[:6] for l in linhas], columns=["data", "open", "high", "low", "close", "volume"])
    df["data"] = pd.to_datetime(df["data"], unit="ms")
    df = df.set_index("data").astype(float).loc[:FIM]
    df.to_csv(CACHE)
    return df


def atributos(df):
    """Só usa informação disponível até o fechamento do próprio dia."""
    c = df["close"]
    ema = lambda s, n: s.ewm(span=n, adjust=False).mean()
    macd = ema(c, 12) - ema(c, 26)
    tr = pd.concat([df["high"] - df["low"], (df["high"] - c.shift()).abs(), (df["low"] - c.shift()).abs()], axis=1).max(axis=1)
    delta = c.diff()
    ganho = delta.clip(lower=0).rolling(14).mean()
    perda = -delta.clip(upper=0).rolling(14).mean()
    return pd.DataFrame({
        "ret_1": c.pct_change(),
        "ret_5": c.pct_change(5),
        "ret_20": c.pct_change(20),
        "macd_hist": (macd - ema(macd, 9)) / c,
        "dist_ema200": c / ema(c, 200) - 1,
        "atr": tr.rolling(14).mean() / c,
        "rsi": 100 * ganho / (ganho + perda),
        "volume_rel": df["volume"] / df["volume"].rolling(20).mean(),
    })


def carteira(posicao, retorno_seguinte):
    """posicao: 1 comprado, 0 fora. Desconta a taxa a cada entrada ou saída."""
    trocas = posicao.diff().abs().fillna(posicao.abs())
    return (1 + posicao * retorno_seguinte - trocas * TAXA).cumprod()


def resumo(curva):
    r = curva.pct_change().fillna(curva.iloc[0] - 1)
    return {"retorno_total": curva.iloc[-1] - 1,
            "sharpe": r.mean() / r.std() * np.sqrt(365) if r.std() else 0.0,
            "pior_queda": (curva / curva.cummax() - 1).min()}


def main():
    df = baixar()
    x = atributos(df)
    futuro = df["close"].pct_change().shift(-1)
    base = x.assign(futuro=futuro).iloc[200:].dropna()
    x, futuro = base.drop(columns="futuro"), base["futuro"]
    y = (futuro > 0).astype(int)

    modelos = {
        "Regressão logística": make_pipeline(StandardScaler(), LogisticRegression(alpha=10)),
        "Random Forest": RandomForestClassifier(n_estimators=300, max_depth=4, min_samples_leaf=30, random_state=42),
    }
    prob = {nome: pd.Series(np.nan, index=x.index) for nome in modelos}
    ingenuo = pd.Series(np.nan, index=x.index)
    # walk-forward: treina no passado, testa no bloco seguinte
    for treino, teste in TimeSeriesSplit(n_splits=6).split(x):
        treino = treino[:-1]  # o alvo do último dia de treino olha o 1º dia de teste
        for nome, m in modelos.items():
            m.fit(x.iloc[treino], y.iloc[treino])
            prob[nome].iloc[teste] = m.predict_proba(x.iloc[teste])[:, 1]
        ingenuo.iloc[teste] = int(y.iloc[treino].mean() > 0.5)

    fora = ingenuo.notna()
    y, futuro, ingenuo = y[fora], futuro[fora], ingenuo[fora]
    posicoes = {"Comprar e segurar": pd.Series(1.0, index=y.index),
                "Regra MACD + EMA200": ((x["macd_hist"] > 0) & (x["dist_ema200"] > 0))[fora].astype(float)}
    print(f"Teste fora da amostra: {y.index[0]:%Y-%m-%d} a {y.index[-1]:%Y-%m-%d} ({len(y)} dias)")
    print(f"Chute na classe mais comum: acurácia {accuracy_score(y, ingenuo):.3f}")
    for nome in modelos:
        p = prob[nome][fora]
        print(f"{nome}: acurácia {accuracy_score(y, p > 0.5):.3f} | AUC {roc_auc_score(y, p):.3f}")
        posicoes[nome] = (p > 0.5).astype(float)

    plt.figure(figsize=(10, 5))
    print(f"\n{'Estratégia':22}{'Retorno':>10}{'Sharpe':>8}{'Pior queda':>12}")
    for nome, pos in posicoes.items():
        curva = carteira(pos, futuro)
        s = resumo(curva)
        print(f"{nome:22}{s['retorno_total']:>10.0%}{s['sharpe']:>8.2f}{s['pior_queda']:>12.0%}")
        plt.plot(curva, label=nome)
    plt.yscale("log")
    plt.title("Crescimento de 1 unidade investida (fora da amostra, com taxas)")
    plt.legend()
    plt.tight_layout()
    plt.savefig("resultado.png", dpi=110)


if __name__ == "__main__":
    main()
