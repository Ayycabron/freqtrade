# SampleStrategyV2: SampleStrategy + 1h trend filter, tight stoploss, exit only in profit, crash protections.
from pandas import DataFrame
import talib.abstract as ta
from technical import qtpylib

from freqtrade.strategy import IStrategy, IntParameter, informative


class SampleStrategyV2(IStrategy):
    INTERFACE_VERSION = 3

    timeframe = "5m"
    can_short = False

    # Exit targets (minutes -> profit). Overwritten by hyperopt (roi space).
    minimal_roi = {"0": 0.04, "30": 0.02, "120": 0.01, "360": 0}

    # Tight stoploss. Overwritten by hyperopt (stoploss space).
    stoploss = -0.05

    # Trailing stop: starts once +2% is reached, trails 1% below the peak.
    trailing_stop = True
    trailing_stop_positive = 0.01
    trailing_stop_positive_offset = 0.02
    trailing_only_offset_is_reached = True

    # The RSI exit signal is only allowed to close a trade that is in profit.
    use_exit_signal = True
    exit_profit_only = True
    exit_profit_offset = 0.0
    ignore_roi_if_entry_signal = False

    process_only_new_candles = True
    # 200 x 1h = 2400 x 5m candles needed to warm up the 1h EMA200.
    startup_candle_count = 2400

    order_types = {
        "entry": "limit",
        "exit": "limit",
        "stoploss": "market",
        "stoploss_on_exchange": False,
    }

    # Hyperoptable parameters
    buy_rsi = IntParameter(15, 40, default=30, space="buy")
    sell_rsi = IntParameter(55, 85, default=70, space="sell")

    @property
    def protections(self):
        return [
            # After a stoploss, wait 5 candles before re-entering that pair.
            {"method": "CooldownPeriod", "stop_duration_candles": 5},
            # 3 stoplosses in 24h on any pair -> stop all trading for 24h (crash guard).
            {
                "method": "StoplossGuard",
                "lookback_period_candles": 288,
                "trade_limit": 3,
                "stop_duration_candles": 288,
                "only_per_pair": False,
            },
        ]

    @informative("1h")
    def populate_indicators_1h(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe["ema200"] = ta.EMA(dataframe, timeperiod=200)
        return dataframe

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe["rsi"] = ta.RSI(dataframe, timeperiod=14)
        bollinger = qtpylib.bollinger_bands(qtpylib.typical_price(dataframe), window=20, stds=2)
        dataframe["bb_lowerband"] = bollinger["lower"]
        dataframe["bb_middleband"] = bollinger["mid"]
        dataframe["bb_upperband"] = bollinger["upper"]
        dataframe["tema"] = ta.TEMA(dataframe, timeperiod=9)
        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe.loc[
            (
                (qtpylib.crossed_above(dataframe["rsi"], self.buy_rsi.value))
                & (dataframe["tema"] <= dataframe["bb_middleband"])
                & (dataframe["tema"] > dataframe["tema"].shift(1))
                # Trend filter: only buy while price is above the 1h EMA200.
                & (dataframe["close"] > dataframe["ema200_1h"])
                & (dataframe["volume"] > 0)
            ),
            "enter_long",
        ] = 1
        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe.loc[
            (
                (qtpylib.crossed_above(dataframe["rsi"], self.sell_rsi.value))
                & (dataframe["tema"] > dataframe["bb_middleband"])
                & (dataframe["tema"] < dataframe["tema"].shift(1))
                & (dataframe["volume"] > 0)
            ),
            "exit_long",
        ] = 1
        return dataframe
