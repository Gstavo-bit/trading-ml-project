import numpy as np
import pandas as pd

from ml import H, alvo, atributos

n = 300
rng = np.random.default_rng(0)
c = pd.Series(100 + rng.normal(0, 1, n).cumsum(), index=pd.date_range("2020-01-01", periods=n))
df = pd.DataFrame({"open": c, "high": c + 1, "low": c - 1, "close": c, "volume": 1000.0})

# sem olhar o futuro: mudar os dias depois do 250 não altera os atributos até o 250
outro = df.copy()
outro.iloc[251:] *= np.linspace(1, 3, n - 251)[:, None]
pd.testing.assert_frame_equal(atributos(df).iloc[:251], atributos(outro).iloc[:251])

# o alvo, esse sim, olha exatamente H pregões à frente
a, b = alvo(df), alvo(outro)
assert np.allclose(a.iloc[22:251 - H], b.iloc[22:251 - H])
assert not np.isclose(a.iloc[250], b.iloc[250])
print("OK")
