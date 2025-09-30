import random
import pandas as pd
from deap import base, creator, tools, algorithms

def generate_signals(ind, row, prev_row):
    signals = []

    rsi = row['rsi']
    macd, macd_prev = row['macd_line'], prev_row['macd_line']
    signal, signal_prev = row['signal_line'], prev_row['signal_line']
    sma5_sma22_dist, sma5_sma22_dist_prev = row['sma5_sma22_dist'], prev_row['sma5_sma22_dist']

    if ind[0] == 1 and rsi > 75:
        signals.append("short")   # RSI resistencia
    if ind[1] == 1 and rsi < 20:
        signals.append("long")    # RSI soporte
    if ind[2] == 1 and abs(rsi - 50) < 2:  
        signals.append("reversal")  # RSI 50 como pivot
    if ind[3] == 1:
        if sma5_sma22_dist < -10:
            signals.append("long")
        elif sma5_sma22_dist > 7:
            signals.append("short")
    if ind[4] == 1 and macd > signal and macd_prev <= signal_prev:
        signals.append("long")    # Cruce MACD al alza
    if ind[4] == 1 and macd < signal and macd_prev >= signal_prev:
        signals.append("short")   # Cruce MACD a la baja

    if signals.count("long") > signals.count("short"):
        return "long"
    elif signals.count("short") > signals.count("long"):
        return "short"
    return None

# ------------ tu backtest ------------
def rsi_limits(rsi_low, rsi_high, df, initial_capital=100000):
    capital = initial_capital
    position = 0
    for i in range(1, len(df)):
        # señal de entrada
        if (df["macd_line"].iloc[i] > df["signal_line"].iloc[i] and
            df["macd_line"].iloc[i-1] <= df["signal_line"].iloc[i-1] and
            df["rsi"].iloc[i] < rsi_low and position == 0):
            position = capital / df["Close"].iloc[i]
        # señal de salida
        elif ((df["macd_line"].iloc[i] < df["signal_line"].iloc[i]) or
              (df["rsi"].iloc[i] > rsi_high)) and position > 0:
            capital = position * df["Close"].iloc[i]
            position = 0
    if position > 0:
        capital = position * df["Close"].iloc[-1]
    return capital

def sma_distance(sma_long_dist, sma_close_dist, df, initial_capital=100000):
    capital = initial_capital
    position = 0
    for i in range(1, len(df)):
        # señal de entrada
        if (df["sma5_sma22_dist"].iloc[i] < sma_long_dist and position == 0):
            position = capital / df["Close"].iloc[i]
        # señal de salida
        elif (df["sma5_sma22_dist"].iloc[i] < sma_close_dist and position > 0):
            capital = position * df["Close"].iloc[i]
            position = 0
    if position > 0:
        capital = position * df["Close"].iloc[-1]
    return capital

def backtest_strategy(ind, df, initial_capital=100000):
    capital = initial_capital
    position = 0
    side = None
    for i in range(1, len(df)):
        row, prev_row = df.iloc[i], df.iloc[i-1]
        signal = generate_signals(ind, df.iloc[i], df.iloc[i-1])

        if signal == "long" and position == 0:
            position = capital / row["Close"]
            side = "long"
        
        if signal == "short" and position == 0:
            position = -capital / row["Close"]
            side = "short"

        elif side == "long" and (signal == "short" or signal == "reversal"):
            capital = position * row["Close"]
            position, side = 0, None

        elif side == "short" and (signal == "long" or signal == "reversal"):
            capital = -position * row["Close"]
            position, side = 0, None

    if position != 0:
        if side == "long":
            capital = position * df["Close"].iloc[-1]
        elif side == "short":
            capital = -position * df["Close"].iloc[-1]

    return capital

# ------------ DEAP ------------
creator.create("FitnessMax", base.Fitness, weights=(1.0,))
creator.create("Individual", list, fitness=creator.FitnessMax)

rsi_toolbox = base.Toolbox()
sma_dist_toolbox = base.Toolbox()
signals_toolbox = base.Toolbox()

# genes: rsi_low (10-50), rsi_high (50-90)
rsi_toolbox.register("attr_rsi_low", random.randint, 10, 40)
rsi_toolbox.register("attr_rsi_high", random.randint, 60, 90)
rsi_toolbox.register("individual", tools.initCycle, creator.Individual,
                 (rsi_toolbox.attr_rsi_low, rsi_toolbox.attr_rsi_high), n=1)
rsi_toolbox.register("population", tools.initRepeat, list, rsi_toolbox.individual)

# genes para sma_distance (sma_long_dist -15 a 0, sma_close_dist -5 a 0)
sma_dist_toolbox.register("attr_sma_long_dist", random.randint, -15, 0)
sma_dist_toolbox.register("attr_sma_close_dist", random.randint, -5, 0)
sma_dist_toolbox.register("individual_sma", tools.initCycle, creator.Individual,
                 (sma_dist_toolbox.attr_sma_long_dist, sma_dist_toolbox.attr_sma_close_dist), n=1)
sma_dist_toolbox.register("population_sma", tools.initRepeat, list, sma_dist_toolbox.individual_sma)

signals_toolbox.register("attr_bool", random.randint, 0, 1)
signals_toolbox.register("attr_rsi_low", random.randint, 10, 40)
signals_toolbox.register("attr_rsi_high", random.randint, 60, 90)

def init_individual():
    return creator.Individual([
        signals_toolbox.attr_bool(),     # usar RSI?
        signals_toolbox.attr_bool(),     # usar SMA?
        signals_toolbox.attr_bool(),     # usar MACD?
        signals_toolbox.attr_rsi_low(),  # RSI bajo
        signals_toolbox.attr_rsi_high()  # RSI alto
    ])

signals_toolbox.register("individual_signals",init_individual)
signals_toolbox.register("population_signals", tools.initRepeat, list, signals_toolbox.individual_signals)

df = pd.read_csv('ggal_data_with_indicators.csv')

def eval_individual(ind):
    # rsi_low, rsi_high = ind
    # capital = rsi_limits(rsi_low, rsi_high, df)
    capital = backtest_strategy(ind, df)
    return capital,  # fitness debe ser tuple

signals_toolbox.register("evaluate", eval_individual)
signals_toolbox.register("mate", tools.cxTwoPoint)
signals_toolbox.register("mutate", tools.mutUniformInt,
                 low=[0,0,0,10,60], 
                 up=[1,1,1,40,90],
                 indpb=0.2)
signals_toolbox.register("select", tools.selTournament, tournsize=3)

sma_dist_toolbox.register("evaluate", eval_individual)
sma_dist_toolbox.register("mate", tools.cxTwoPoint)
sma_dist_toolbox.register("mutate", tools.mutUniformInt, low=[-15,-5], up=[0,0], indpb=0.1)
sma_dist_toolbox.register("select", tools.selTournament, tournsize=3)

# ------------ Evolución ------------
# pop = sma_dist_toolbox.population_sma(n=50)  # población inicial
# algorithms.eaSimple(pop, sma_dist_toolbox, cxpb=0.5, mutpb=0.2, ngen=20, verbose=True)

# best_ind = tools.selBest(pop, 1)[0]
# print("Mejores parámetros encontrados:", best_ind)

pop = signals_toolbox.population_signals(n=100)  
algorithms.eaSimple(pop, signals_toolbox, cxpb=0.5, mutpb=0.2, ngen=40, verbose=True)

best_ind = tools.selBest(pop, 1)[0]
print("Mejores parámetros encontrados:", best_ind)
print("Capital final:", eval_individual(best_ind))
