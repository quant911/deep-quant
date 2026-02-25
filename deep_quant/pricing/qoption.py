import pandas as pd
from typing import Optional

import QuantLib as ql


type QDate = pd.Timestamp


def _to_ql_date(ts: pd.Timestamp) -> ql.Date:
    return ql.Date(ts.day, ts.month, ts.year)


class QOption(object):
    def __init__(self, is_call: bool, strike: float, maturity: QDate, underlying: str):
        self.is_call = is_call
        self.strike = strike
        self.maturity = maturity
        self.underlying: str = underlying  # ticker of the underlying asset, e.g. "SPX", "AAPL", "SPY"


class QMarketEnvironment(object):
    _instance: Optional["QMarketEnvironment"] = None

    def __new__(cls) -> "QMarketEnvironment":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def get_spot(self, underlying: str) -> float:
        pass  # assume implemented

    def get_volatility(self, underlying: str, ttm: float) -> float:
        pass  # assume implemented

    def get_dividend_yield(self, underlying: str, ttm: float) -> float:
        pass  # assume implemented

    def get_risk_free_rate(self, ttm: float) -> float:
        pass  # assume implemented


# only consider European pricing
class QOptionPricer(object):
    def __init__(self):
        pass  # assume pricer is the model

    def price(self, price_date: QDate, option: QOption) -> float:
        ql.Settings.instance().evaluationDate = _to_ql_date(price_date)
        eval_date = _to_ql_date(price_date)
        maturity_date = _to_ql_date(option.maturity)
        ttm = (option.maturity - price_date).days / 365.0

        option_type_ql = ql.Option.Call if option.is_call else ql.Option.Put
        payoff = ql.PlainVanillaPayoff(option_type_ql, option.strike)
        exercise = ql.EuropeanExercise(maturity_date)
        european_option = ql.VanillaOption(payoff, exercise)

        env = QMarketEnvironment()
        underlying_ticker: str = option.underlying
        spot = env.get_spot(underlying_ticker)
        vol = env.get_volatility(underlying_ticker, ttm)
        rate = env.get_risk_free_rate(ttm)
        dividend = env.get_dividend_yield(underlying_ticker, ttm)

        day_counter = ql.Actual365Fixed()
        calendar = ql.NullCalendar()
        spot_handle = ql.QuoteHandle(ql.SimpleQuote(spot))
        rate_curve = ql.YieldTermStructureHandle(
            ql.FlatForward(eval_date, rate, day_counter)
        )
        dividend_curve = ql.YieldTermStructureHandle(
            ql.FlatForward(eval_date, dividend, day_counter)
        )
        vol_handle = ql.BlackVolTermStructureHandle(
            ql.BlackConstantVol(eval_date, calendar, vol, day_counter)
        )

        process = ql.BlackScholesMertonProcess(
            spot_handle, dividend_curve, rate_curve, vol_handle
        )
        european_option.setPricingEngine(ql.AnalyticEuropeanEngine(process))
        return float(european_option.NPV())