"""Unit tests for QOptionPricer.price()."""

import pandas as pd

from deep_quant.pricing.qoption import QMarketEnvironment, QOption, QOptionPricer


class TestQOptionPricerPrice:
    """Tests for QOptionPricer.price()."""

    def test_itm_call(self):
        """ITM call (spot > strike) should have positive price >= intrinsic."""
        price_date = pd.Timestamp("2024-01-15")
        maturity = pd.Timestamp("2024-06-21")
        spot = 110.0
        strike = 100.0
        option = QOption(True, strike, maturity, "SPY")
        pricer = QOptionPricer()
        env = QMarketEnvironment()
        env.get_spot = lambda u: spot
        env.get_volatility = lambda u, t: 0.2
        env.get_risk_free_rate = lambda t: 0.05
        env.get_dividend_yield = lambda u, t: 0.0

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
        option = QOption(False, strike, maturity, "SPY")
        pricer = QOptionPricer()
        env = QMarketEnvironment()
        env.get_spot = lambda u: spot
        env.get_volatility = lambda u, t: 0.2
        env.get_risk_free_rate = lambda t: 0.05
        env.get_dividend_yield = lambda u, t: 0.0

        result = pricer.price(price_date, option)

        intrinsic = strike - spot
        assert result > 0
        assert result >= intrinsic
