import pandas as pd

import QuantLib as ql


type QDate = pd.Timestamp


def _to_ql_date(ts: pd.Timestamp) -> ql.Date:
    return ql.Date(ts.day, ts.month, ts.year)


class QOption(object):
    def __init__(self, option_type, strike, maturity, underlying):
        self.option_type = option_type
        self.strike = strike
        self.maturity = maturity
        self.underlying = underlying


# only consider European pricing
class QOptionPricer(object):
    def __init__(self):
        pass  # assume pricer is the model

    def price(self, price_date: QDate, option: QOption) -> float:
        ql.Settings.instance().evaluationDate = _to_ql_date(price_date)
        eval_date = _to_ql_date(price_date)
        maturity_date = _to_ql_date(option.maturity)

        option_type_ql = (
            ql.Option.Call
            if str(option.option_type).lower() == "call"
            else ql.Option.Put
        )
        payoff = ql.PlainVanillaPayoff(option_type_ql, option.strike)
        exercise = ql.EuropeanExercise(maturity_date)
        european_option = ql.VanillaOption(payoff, exercise)

        underlying = option.underlying
        spot = float(getattr(underlying, "spot", underlying))
        vol = float(getattr(underlying, "volatility", 0.2))
        rate = float(getattr(underlying, "risk_free_rate", 0.05))
        dividend = float(getattr(underlying, "dividend_yield", 0.0))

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