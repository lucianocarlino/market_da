import pandas as pd

ruta = 'ggal_data_with_indicators.csv'

df = pd.read_csv(ruta)

print(df['histogram'].head(60))