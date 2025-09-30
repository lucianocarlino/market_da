import numpy as np

def sma(data, periods):
    '''
    Calculate Simple Moving Average
    :param data: List or pandas Series of prices
    :param periods: The number of periods to consider for the SMA
    :return: List of SMA values
    '''
    return data.rolling(window=periods).mean()

def ema(data, periods):
    """
    Calculate Exponential Moving Average (EMA)
    :param data: List or pandas Series of prices
    :param periods: The number of periods to consider for the EMA
    :return: List of EMA values
    """
    k = 2 / (periods + 1)
    return data.ewm(alpha=k, adjust=False).mean()

def macd(data, short_periods=12, long_periods=26, signal_periods=9):
    '''
    Calculate MACD (Moving Average Convergence Divergence)
    :param data: List or pandas Series of prices
    :param short_periods: The number of periods for the short-term EMA
    :param long_periods: The number of periods for the long-term EMA
    :param signal_periods: The number of periods for the signal line EMA
    :return: Tuple of (MACD line, Signal line)
    '''
    short_ema = ema(data, short_periods)
    long_ema = ema(data, long_periods)
    macd_line = short_ema - long_ema
    signal_line = ema(macd_line, signal_periods)
    histogram = macd_line - signal_line
    return macd_line, signal_line, histogram

def rsi(data, periods=14):
    '''
    Calculate Relative Strength Index (RSI)
    :param data: List or pandas Series of prices
    :param periods: The number of periods to consider for the RSI
    :return: List of RSI values
    '''
    deltas = np.diff(data)
    seed = deltas[:periods + 1]
    up = seed[seed >= 0].sum() / periods
    down = -seed[seed < 0].sum() / periods
    rs = up / down if down != 0 else 0
    return 100 - (100 / (1 + rs))

def sma_slope(data):
    '''
    Calculate the slope of the Simple Moving Average (SMA)
    :param data: List or pandas Series of prices
    :return: List of SMA slope values
    '''
    return np.gradient(data)