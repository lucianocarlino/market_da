import pandas as pd
from technical_indicators import sma, macd, rsi

ruta = 'ggal_data.csv'

df = pd.read_csv(ruta)

df['sma5'] = sma(df['Close'], 5)
df['sma22'] = sma(df['Close'], 22)
df['sma260'] = sma(df['Close'], 260)

macd_line, signal_line, histogram = macd(df['Close'])
df['macd_line'] = macd_line
df['signal_line'] = signal_line
df['histogram'] = histogram

df['rsi'] = rsi(df['Close'])

df.to_csv('ggal_data_with_indicators.csv', index=False)