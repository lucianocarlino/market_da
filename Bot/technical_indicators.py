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
    ema_values = []
    k = 2 / (periods + 1)
    for i in range(len(data)):
        if i < periods - 1:
            ema_values.append(None)  # Not enough data to calculate EMA
        elif i == periods - 1:
            sma = sum(data[:periods]) / periods
            ema_values.append(sma)  # First EMA value is the SMA
        else:
            ema = (data[i] - ema_values[i - 1]) * k + ema_values[i - 1]
            ema_values.append(ema)
    return ema_values