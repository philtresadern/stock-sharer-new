"""
Allocation generator for creating portfolio allocations.
"""
import numpy as np
from typing import List
from itertools import product


class AllocationGenerator:
    """Generates portfolio allocations based on specified constraints."""

    @staticmethod
    def generate_allocations(
        num_assets: int,
        granularity: int = 5
    ) -> np.ndarray:
        """
        Generate all possible allocations with specified granularity.

        Args:
            num_assets: Number of assets in the portfolio
            granularity: Allocation granularity in percentage (e.g., 5 for 5%)

        Returns:
            numpy array of shape (n_allocations, num_assets) where each row
            represents an allocation and sums to 100%
        """
        # Generate all possible percentages
        possible_values = list(range(0, 101, granularity))

        # Generate all combinations
        all_combinations = product(possible_values, repeat=num_assets)

        # Filter to only keep combinations that sum to 100
        valid_allocations = [
            combo for combo in all_combinations
            if sum(combo) == 100
        ]

        # Convert to numpy array and normalize to decimal form (0-1)
        allocations = np.array(valid_allocations) / 100.0

        return allocations

    @staticmethod
    def generate_random_allocations(
        num_assets: int,
        num_allocations: int = 1000
    ) -> np.ndarray:
        """
        Generate random allocations using Dirichlet distribution.

        Args:
            num_assets: Number of assets in the portfolio
            num_allocations: Number of random allocations to generate

        Returns:
            numpy array of shape (num_allocations, num_assets)
        """
        # Use Dirichlet distribution for random allocations
        # Alpha = 1 gives uniform distribution over the simplex
        allocations = np.random.dirichlet(
            alpha=np.ones(num_assets),
            size=num_allocations
        )

        return allocations

    @staticmethod
    def get_equal_weight_allocation(num_assets: int) -> np.ndarray:
        """
        Generate an equal-weight allocation.

        Args:
            num_assets: Number of assets in the portfolio

        Returns:
            numpy array of shape (num_assets,) with equal weights
        """
        return np.ones(num_assets) / num_assets

    @staticmethod
    def count_allocations(num_assets: int, granularity: int = 5) -> int:
        """
        Count how many valid allocations exist for given parameters.

        This uses the stars and bars combinatorial formula:
        C(n + k - 1, k - 1) where n = 100/granularity and k = num_assets

        Args:
            num_assets: Number of assets
            granularity: Allocation granularity in percentage

        Returns:
            Number of valid allocations
        """
        from math import comb

        n = 100 // granularity
        k = num_assets

        return comb(n + k - 1, k - 1)
