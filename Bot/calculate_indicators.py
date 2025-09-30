import pandas as pd
from technical_indicators import sma, macd, rsi, sma_slope

ruta = 'ggal_data.csv'

df = pd.read_csv(ruta)

df = df.iloc[::-1].reset_index(drop=True)

df['sma5'] = sma(df['Close'], 5)
df['sma22'] = sma(df['Close'], 22)
df['sma260'] = sma(df['Close'], 260)

macd_line, signal_line, histogram = macd(df['Close'])
df['macd_line'] = macd_line
df['signal_line'] = signal_line
df['histogram'] = histogram

df['rsi'] = rsi(df['Close'])

df['sma5_sma22_dist'] = (df['sma5'] - df['sma22']) / df['sma22'] * 100

df['sma5_slope'] = sma_slope(df['sma5'])
df['sma22_slope'] = sma_slope(df['sma22'])
df['sma260_slope'] = sma_slope(df['sma260'])

df.to_csv('ggal_data_with_indicators.csv', index=False)