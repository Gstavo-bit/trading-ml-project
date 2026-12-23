# Machine Learning aplicado a séries financeiras

É possível prever se o Bitcoin vai fechar em alta amanhã usando indicadores técnicos? Este projeto testa essa pergunta **fora da amostra** e compara os modelos com regras simples.

## Método

- **Dados:** candles diários BTC/USDT da API pública da Binance (2018 a nov/2026), baixados pelo próprio script
- **Atributos:** retornos, MACD, distância da EMA 200, ATR, RSI e volume relativo, só com informação disponível no fechamento do dia
- **Modelos:** regressão logística e Random Forest (scikit-learn)
- **Validação:** walk-forward (`TimeSeriesSplit`): treina no passado e testa no período seguinte
- **Backtest:** comprado ou fora, com taxa de 0,1% por troca

## Resultado

```
Teste fora da amostra: 2019-10-02 a 2026-11-29 (2616 dias)
Chute na classe mais comum: acurácia 0.504
Regressão logística: acurácia 0.514 | AUC 0.539
Random Forest: acurácia 0.523 | AUC 0.536

Estratégia               Retorno  Sharpe  Pior queda
Comprar e segurar           612%    0.76        -77%
Regra MACD + EMA200         317%    0.82        -35%
Regressão logística         323%    0.65        -74%
Random Forest               167%    0.53        -78%
```

![Crescimento por estratégia](resultado.png)

**Leitura honesta:** os modelos acertam só um pouco mais que o chute (cerca de 51% a 52% contra 50%) e não superam comprar e segurar em retorno total. A regra simples MACD + EMA200 teve a menor queda e o melhor Sharpe. Com estes atributos, não há evidência de uma vantagem que valha operar.

## Como rodar

```bash
pip install -r requirements.txt
python test_ml.py   # confere que não há vazamento do futuro e que a taxa é cobrada
python ml.py
```

## Limitações e próximos passos

Um único ativo, sem ajuste de hiperparâmetros, sem slippage. Próximos passos: testar outros ativos e horizontes.

*Projeto de estudo. Não é recomendação de investimento.*

---

## Estratégia original em Pine Script (`strategy.pine`)

Quantitative trading strategy using MACD, EMA trend filtering, and ATR-based risk management for financial market analysis.
⭐ If you find this project interesting, feel free to connect with me on LinkedIn. Gustavo Alvares Pereira de Melo
# 📊 Financial Market Trading Strategy (MACD + Trend + Risk Management)

## 🚀 Overview
This project implements a quantitative trading strategy designed to analyze financial markets using technical indicators and structured decision-making logic.

The strategy combines momentum, trend filtering, and volatility-based risk management to identify potential trading opportunities.

## ⚙️ Strategy Components

### 📈 Momentum (MACD)
- Detects trend reversals and momentum shifts
- Generates buy/sell signals based on crossovers

### 📉 Trend Filter (EMA)
- Uses a long-term Exponential Moving Average (EMA)
- Only allows long positions in uptrends and short positions in downtrends

### ⚖️ Risk Management (ATR)
- Stop-loss and take-profit levels are dynamically defined using ATR
- Helps control risk and adapt to market volatility

---

## 🧠 Strategy Logic

### ✅ Long Entry
- MACD crosses above signal line  
- Price is above EMA (uptrend confirmation)

### ❌ Short Entry
- MACD crosses below signal line  
- Price is below EMA (downtrend confirmation)

### 🔒 Exit Strategy
- Stop-loss based on ATR  
- Take-profit using risk/reward ratio  

---

## 📊 Features
- Trend-following system  
- Volatility-adjusted risk management  
- Backtesting-ready (TradingView)  
- Clean and modular structure  

---

## 🛠 Technologies
- Pine Script (TradingView)
- Technical Analysis
- Quantitative Trading Concepts

---

## 📈 Results
*(Add screenshots here from TradingView)*

Examples:
- Backtest performance
- Trade entries/exits
- Equity curve

---


---

## ⚠️ Disclaimer
This project is for educational purposes only.  
It does not guarantee profits or financial returns.

---

## 👨‍💻 Author
Gustavo — Data Science & AI Student  

## 📁 Project Structure
