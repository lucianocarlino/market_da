import pandas as pd

ruta = 'ggal_data.csv'

df = pd.read_csv(ruta)

numeric_columns = ['Open', 'High', 'Low', 'Close', 'Volume']

df[numeric_columns] = df[numeric_columns].replace(',', '', regex=True)

df.to_csv('ggal_data.csv', index=False)