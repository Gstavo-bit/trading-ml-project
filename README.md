# Previsão de risco da PETR3 com Machine Learning

Quanto a ação da Petrobras (PETR3) vai oscilar nos próximos 5 pregões? Essa resposta serve para definir tamanho de posição e distância de stop.

## Resultado

Testado **fora da amostra** em quase 15 anos, o modelo linear erra cerca de **15% menos** que a média histórica e **23% menos** que repetir a última semana.

```
PETR3, teste fora da amostra: 2012-01-06 a 2026-11-23 (3680 pregões)

Previsão                       R²  Erro médio
Média histórica             -0.07       0.463
Repetir a última semana     -0.31       0.514
Regressão linear             0.23       0.394
Random Forest                0.17       0.409
```

![Previsto x realizado](resultado.png)

O R² de 0,23 significa que o modelo explica parte da variação do risco, não toda. Ele prevê **quanto** o preço deve oscilar, não **para que lado**.

## Método

- **Dados:** PETR3 diária, ajustada por proventos (Yahoo Finance, 2010 a nov/2026), baixada pelo próprio script
- **Atributos:** volatilidade e amplitude de 1, 5 e 22 dias, queda recente e volume relativo
- **Modelos:** regressão linear (no estilo HAR) e Random Forest, comparados com duas referências simples
- **Validação:** walk-forward com intervalo de 5 dias entre treino e teste, para não vazar o futuro

## Como rodar

```bash
pip install -r requirements.txt
python test_ml.py   # confere que não há vazamento de dados futuros
python ml.py
```

## Limitações

Um único ativo, sem ajuste de hiperparâmetros. Notícias e eventos inesperados não entram no modelo.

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
