# Portfolio Allocation Simulator

A web-based tool for analyzing portfolio performance across different asset allocations using historical stock data.

## Features

- **Multiple Assets**: Analyze portfolios with 3 stocks/ETFs/funds
- **Comprehensive Allocation Analysis**: Generates all possible allocations with 5% granularity
- **Rolling Window Analysis**: Evaluate performance across different time periods to understand return distributions
- **Flexible Rebalancing**: Choose from buy-and-hold, weekly, monthly, quarterly, or yearly rebalancing
- **Historical Data**: Powered by Yahoo Finance with automatic caching
- **Interactive Dashboard**: Built with Dash/Plotly for a responsive user experience
- **CSV Export**: Download results for further analysis

## Requirements

- Python 3.8+
- See `requirements.txt` for Python package dependencies

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd stock-sharer
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Start the application:
```bash
python app.py
```

2. Open your web browser and navigate to:
```
http://localhost:8050
```

3. Enter your parameters:
   - **Ticker Symbols**: Enter 3 ticker symbols (e.g., AAPL, MSFT, GOOGL)
   - **Time Period**: Select predefined periods (1Y, 3Y, 5Y, 10Y, Max) or custom date range
   - **Rebalancing Frequency**: Choose how often to rebalance the portfolio
   - **Rolling Window**: Optionally analyze returns across rolling time periods

4. Click "Calculate Allocations" to see results

5. Review the results:
   - **Best Allocation**: The allocation with the highest annualized return
   - **Equal-Weight Benchmark**: Performance of a 33.3%/33.3%/33.3% allocation
   - **All Allocations Table**: Sortable, filterable table of all possible allocations
   - **Export**: Click the Export button to download results as CSV

## How It Works

### Allocation Generation
The tool generates all possible portfolio allocations where:
- Each asset's allocation is a multiple of 5%
- All allocations sum to 100%
- For 3 assets with 5% granularity, this yields 231 unique allocations

### Return Calculation
Returns are calculated using weekly price data:
- **Buy-and-Hold**: Calculate cumulative returns without rebalancing
- **Rebalanced**: Periodically reset allocations to target weights
- **Annualized**: All returns are annualized for easy comparison

### Rolling Window Analysis
When a rolling window is selected, the tool:
1. Divides the historical data into overlapping windows
2. Calculates returns for each allocation in each window
3. Reports mean, standard deviation, min, and max returns across all windows

This provides insight into how consistent the returns are across different market conditions.

## Project Structure

```
stock-sharer/
├── app.py                      # Main Dash application
├── data_fetcher.py            # Yahoo Finance data fetching with caching
├── allocation_generator.py    # Portfolio allocation generation
├── portfolio_calculator.py    # Return calculation engine
├── requirements.txt           # Python dependencies
├── DESIGN.md                  # Design document
├── README.md                  # This file
└── .cache/                    # Cached stock data (auto-generated)
```

## Deployment

### Local Development
The app runs locally on port 8050 by default.

### Heroku Deployment
The application is ready for Heroku deployment:

1. Create a Heroku app:
```bash
heroku create your-app-name
```

2. Add a `Procfile`:
```
web: gunicorn app:server
```

3. Add `gunicorn` to requirements.txt:
```bash
echo "gunicorn==21.2.0" >> requirements.txt
```

4. Update `app.py` to expose the server:
```python
server = app.server  # Add this line after app = dash.Dash(...)
```

5. Deploy:
```bash
git add .
git commit -m "Prepare for Heroku deployment"
git push heroku main
```

## Configuration

### Cache Duration
Data is cached for 1 hour by default. To change this, modify `CACHE_DURATION_HOURS` in `data_fetcher.py`:

```python
CACHE_DURATION_HOURS = 1  # Change this value
```

### Data Frequency
Weekly data is used by default for a balance of accuracy and performance. To change this, modify the `interval` parameter in `app.py`:

```python
price_data, failed = data_fetcher.fetch_data(
    tickers,
    start_date=start,
    end_date=end,
    interval='1wk'  # Options: '1d', '1wk', '1mo'
)
```

## Limitations

- Currently supports exactly 3 assets (future versions will support 4+)
- Uses Yahoo Finance data (free but may have rate limits)
- Assumes no transaction costs or taxes
- Does not include dividends in return calculations
- Supports GBP currency tickers

## Future Enhancements

- Support for 4+ assets
- Save and share simulation results
- Additional return metrics (Sharpe ratio, volatility, max drawdown)
- Efficient frontier visualization
- Benchmark comparison (S&P 500, FTSE 100)
- Transaction cost modeling

## Troubleshooting

### "Failed to fetch data for: [ticker]"

This is the most common issue. Here's how to diagnose and fix it:

**1. Test the data fetcher:**
```bash
python test_data_fetch.py
```
This will test multiple tickers and show you exactly what's failing.

**2. Check ticker format:**
- US stocks: Use plain ticker (e.g., `AAPL`, `MSFT`, `GOOGL`)
- UK stocks: Add `.L` suffix (e.g., `BARC.L`, `HSBA.L`, `BP.L`)
- Other exchanges: Check Yahoo Finance for correct suffix

**3. Network/Firewall Issues:**

If deployed on a cloud platform and getting "Failed to fetch" for all tickers:
- Your platform may be blocking Yahoo Finance API
- Try these platforms known to work: **Render**, **Railway**, **Fly.io**
- Avoid: Some shared hosting platforms block external API calls

**4. Deployment-specific fixes:**

**Render/Railway/Fly.io:**
- Should work out of the box
- If failing, check platform status and retry

**Heroku:**
- May have network restrictions on free tier
- Try upgrading to paid tier or use Render instead

**PythonAnywhere:**
- Free tier restricts external API calls
- Upgrade to paid account or use Render

**5. Yahoo Finance Temporarily Down:**
- The app tries 3 different Yahoo Finance endpoints
- If all fail, wait 10-15 minutes and retry
- Check https://finance.yahoo.com in your browser

### Slow Performance
- Reduce the number of allocations by increasing granularity
- Use shorter time periods
- Clear the cache directory (`.cache/`) to free up disk space

### Import Errors
Ensure all dependencies are installed:
```bash
pip install -r requirements.txt --upgrade
```

### Testing Locally
Run locally to verify everything works:
```bash
python test_data_fetch.py  # Test data fetching
python app.py              # Run the app locally
```
If it works locally but not in deployment, it's a platform network issue.

## License

See LICENSE file for details.

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.
