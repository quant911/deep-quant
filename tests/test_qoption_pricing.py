"""Unit tests for QOptionPricer.price()."""

from types import SimpleNamespace

import pandas as pd

from deep_quant.pricing.qoption import QOption, QOptionPricer


def _underlying(spot: float, volatility: float = 0.2, risk_free_rate: float = 0.05, dividend_yield: float = 0.0):
    return SimpleNamespace(
        spot=spot,
        volatility=volatility,
        risk_free_rate=risk_free_rate,
        dividend_yield=dividend_yield,
    )


class TestQOptionPricerPrice:
    """Tests for QOptionPricer.price()."""

    def test_itm_call(self):
        """ITM call (spot > strike) should have positive price >= intrinsic."""
        price_date = pd.Timestamp("2024-01-15")
        maturity = pd.Timestamp("2024-06-21")
        spot = 110.0
        strike = 100.0
        underlying = _underlying(spot=spot)
        option = QOption("call", strike, maturity, underlying)
        pricer = QOptionPricer()

        result = pricer.price(price_date, option)

        intrinsic = spot - strike
        assert result > 0
        assert result >= intrinsic

    def test_itm_put(self):
        """ITM put (spot < strike) should have positive price >= intrinsic."""
        price_date = pd.Timestamp("2024-01-15")
        maturity = pd.Timestamp("2024-06-21")
        spot = 90.0
        strike = 100.0
        underlying = _underlying(spot=spot)
        option = QOption("put", strike, maturity, underlying)
        pricer = QOptionPricer()

        result = pricer.price(price_date, option)

        intrinsic = strike - spot
        assert result > 0
        assert result >= intrinsic
