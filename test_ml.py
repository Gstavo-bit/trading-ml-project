import numpy as np
import pandas as pd

from ml import TAXA, atributos, carteira

n = 300
rng = np.random.default_rng(0)
c = pd.Series(100 + rng.normal(0, 1, n).cumsum(), index=pd.date_range("2020-01-01", periods=n))
df = pd.DataFrame({"open": c, "high": c + 1, "low": c - 1, "close": c, "volume": 1000.0})

# sem olhar o futuro: mudar os dias depois do 250 não altera os atributos até o 250
outro = df.copy()
outro.iloc[251:] *= 3
pd.testing.assert_frame_equal(atributos(df).iloc[:251], atributos(outro).iloc[:251])

# taxa cobrada na entrada e na saída
pos = pd.Series([1.0, 0.0])
assert np.isclose(carteira(pos, pd.Series([0.0, 0.0])).iloc[-1], (1 - TAXA) ** 2)
print("OK")
