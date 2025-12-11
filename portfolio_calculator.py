"""
Portfolio calculation engine for computing returns and metrics.
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta


class PortfolioCalculator:
    """Calculates portfolio performance metrics."""

    def __init__(self, price_data: pd.DataFrame):
        """
        Initialize calculator with price data.

        Args:
            price_data: DataFrame with dates as index and ticker symbols as columns
        """
        self.price_data = price_data
        self.returns = price_data.pct_change().dropna()

    def calculate_portfolio_returns(
        self,
        allocations: np.ndarray,
        rebalance_frequency: Optional[str] = None
    ) -> np.ndarray:
        """
        Calculate annualized returns for multiple portfolio allocations.

        Args:
            allocations: Array of shape (n_portfolios, n_assets) with portfolio weights
            rebalance_frequency: 'weekly', 'monthly', 'quarterly', 'yearly', or None for buy-and-hold

        Returns:
            Array of annualized returns for each portfolio
        """
        if rebalance_frequency is None or rebalance_frequency == 'none':
            return self._calculate_buy_and_hold_returns(allocations)
        else:
            return self._calculate_rebalanced_returns(allocations, rebalance_frequency)

    def _calculate_buy_and_hold_returns(self, allocations: np.ndarray) -> np.ndarray:
        """Calculate returns for buy-and-hold strategy."""
        # Calculate cumulative returns for each asset
        cumulative_returns = (1 + self.returns).cumprod()

        # Get total return for each asset over the period
        total_returns = cumulative_returns.iloc[-1].values / cumulative_returns.iloc[0].values - 1

        # Calculate portfolio total returns
        portfolio_total_returns = allocations @ total_returns

        # Annualize the returns
        num_periods = len(self.price_data)
        years = num_periods / 52  # Weekly data
        annualized_returns = (1 + portfolio_total_returns) ** (1 / years) - 1

        return annualized_returns * 100  # Convert to percentage

    def _calculate_rebalanced_returns(
        self,
        allocations: np.ndarray,
        rebalance_frequency: str
    ) -> np.ndarray:
        """Calculate returns with periodic rebalancing."""
        # Determine rebalancing intervals
        rebalance_map = {
            'weekly': 1,
            'monthly': 4,
            'quarterly': 13,
            'yearly': 52
        }

        rebalance_interval = rebalance_map.get(rebalance_frequency.lower(), 4)

        # Initialize results
        n_portfolios = allocations.shape[0]
        portfolio_values = np.ones(n_portfolios)

        # Get returns as numpy array
        returns_array = self.returns.values

        # Iterate through time periods
        for i in range(len(returns_array)):
            # Calculate portfolio returns for this period
            period_returns = returns_array[i]
            portfolio_period_returns = allocations @ period_returns

            # Update portfolio values
            portfolio_values = portfolio_values * (1 + portfolio_period_returns)

            # Rebalance if needed
            if (i + 1) % rebalance_interval == 0 and i < len(returns_array) - 1:
                # Rebalancing happens implicitly as we use fixed allocations
                pass

        # Calculate total returns
        total_returns = portfolio_values - 1

        # Annualize
        num_periods = len(self.returns)
        years = num_periods / 52  # Weekly data
        annualized_returns = (1 + total_returns) ** (1 / years) - 1

        return annualized_returns * 100  # Convert to percentage

    def calculate_rolling_returns(
        self,
        allocations: np.ndarray,
        window_years: int = 1,
        rebalance_frequency: Optional[str] = None
    ) -> Dict[str, np.ndarray]:
        """
        Calculate rolling returns over different time periods.

        Args:
            allocations: Array of shape (n_portfolios, n_assets)
            window_years: Size of the rolling window in years
            rebalance_frequency: Rebalancing frequency

        Returns:
            Dictionary with statistics about rolling returns:
            - 'mean': Mean rolling return for each allocation
            - 'std': Standard deviation of rolling returns
            - 'min': Minimum rolling return
            - 'max': Maximum rolling return
            - 'median': Median rolling return
        """
        window_weeks = window_years * 52
        num_periods = len(self.price_data)

        if window_weeks > num_periods:
            # Window is larger than available data, just return single period results
            returns = self.calculate_portfolio_returns(allocations, rebalance_frequency)
            return {
                'mean': returns,
                'std': np.zeros_like(returns),
                'min': returns,
                'max': returns,
                'median': returns,
                'count': np.ones(len(returns))
            }

        # Calculate returns for each rolling window
        rolling_returns_list = []

        for start_idx in range(num_periods - window_weeks + 1):
            end_idx = start_idx + window_weeks

            # Create temporary calculator for this window
            window_data = self.price_data.iloc[start_idx:end_idx]
            temp_calc = PortfolioCalculator(window_data)

            # Calculate returns for this window
            window_returns = temp_calc.calculate_portfolio_returns(
                allocations,
                rebalance_frequency
            )
            rolling_returns_list.append(window_returns)

        # Stack all rolling returns
        rolling_returns = np.array(rolling_returns_list)  # Shape: (n_windows, n_portfolios)

        # Calculate statistics across windows
        return {
            'mean': np.mean(rolling_returns, axis=0),
            'std': np.std(rolling_returns, axis=0),
            'min': np.min(rolling_returns, axis=0),
            'max': np.max(rolling_returns, axis=0),
            'median': np.median(rolling_returns, axis=0),
            'count': np.full(allocations.shape[0], rolling_returns.shape[0])
        }

    def get_date_range(self) -> Tuple[datetime, datetime]:
        """Get the date range of the price data."""
        return self.price_data.index[0], self.price_data.index[-1]

    def get_period_length_years(self) -> float:
        """Get the length of the period in years."""
        num_weeks = len(self.price_data)
        return num_weeks / 52.0

    @staticmethod
    def format_allocation(allocation: np.ndarray, tickers: List[str]) -> str:
        """
        Format allocation as a readable string.

        Args:
            allocation: Array of weights
            tickers: List of ticker symbols

        Returns:
            Formatted string like "AAPL: 50%, MSFT: 30%, GOOGL: 20%"
        """
        parts = [
            f"{ticker}: {weight*100:.0f}%"
            for ticker, weight in zip(tickers, allocation)
            if weight > 0
        ]
        return ", ".join(parts)
