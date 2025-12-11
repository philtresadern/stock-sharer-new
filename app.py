"""
Portfolio Allocation Simulator - Main Dash Application
"""
import dash
from dash import dcc, html, Input, Output, State, dash_table
import dash_bootstrap_components as dbc
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import io
import base64

from data_fetcher import DataFetcher
from allocation_generator import AllocationGenerator
from portfolio_calculator import PortfolioCalculator


# Initialize Dash app with Bootstrap theme
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    suppress_callback_exceptions=True
)
app.title = "Portfolio Allocation Simulator"

# Expose server for gunicorn
server = app.server

# Initialize components
data_fetcher = DataFetcher()
allocation_generator = AllocationGenerator()


# App Layout
app.layout = dbc.Container([
    # Header
    dbc.Row([
        dbc.Col([
            html.H1("Portfolio Allocation Simulator", className="text-center mb-3 mt-4"),
            html.P(
                "Analyze portfolio performance across different asset allocations using historical data.",
                className="text-center text-muted mb-4"
            )
        ])
    ]),

    # Error Alert (initially hidden)
    dbc.Row([
        dbc.Col([
            dbc.Alert(
                id="error-alert",
                is_open=False,
                dismissable=True,
                color="danger"
            )
        ])
    ]),

    # Input Form
    dbc.Card([
        dbc.CardBody([
            html.H4("Input Parameters", className="mb-3"),

            # Ticker Inputs
            dbc.Row([
                dbc.Col([
                    dbc.Label("Ticker 1:"),
                    dbc.Input(
                        id="ticker-1",
                        placeholder="e.g., AAPL",
                        type="text",
                        className="mb-2"
                    )
                ], width=4),
                dbc.Col([
                    dbc.Label("Ticker 2:"),
                    dbc.Input(
                        id="ticker-2",
                        placeholder="e.g., MSFT",
                        type="text",
                        className="mb-2"
                    )
                ], width=4),
                dbc.Col([
                    dbc.Label("Ticker 3:"),
                    dbc.Input(
                        id="ticker-3",
                        placeholder="e.g., GOOGL",
                        type="text",
                        className="mb-2"
                    )
                ], width=4),
            ], className="mb-3"),

            # Time Period Selection
            dbc.Row([
                dbc.Col([
                    dbc.Label("Time Period:"),
                    dcc.Dropdown(
                        id="time-period",
                        options=[
                            {"label": "1 Year", "value": "1Y"},
                            {"label": "3 Years", "value": "3Y"},
                            {"label": "5 Years", "value": "5Y"},
                            {"label": "10 Years", "value": "10Y"},
                            {"label": "Maximum", "value": "MAX"},
                            {"label": "Custom Range", "value": "CUSTOM"}
                        ],
                        value="5Y",
                        className="mb-2"
                    )
                ], width=4),
                dbc.Col([
                    dbc.Label("Rebalancing Frequency:"),
                    dcc.Dropdown(
                        id="rebalance-frequency",
                        options=[
                            {"label": "No Rebalancing (Buy & Hold)", "value": "none"},
                            {"label": "Weekly", "value": "weekly"},
                            {"label": "Monthly", "value": "monthly"},
                            {"label": "Quarterly", "value": "quarterly"},
                            {"label": "Yearly", "value": "yearly"}
                        ],
                        value="none",
                        className="mb-2"
                    )
                ], width=4),
                dbc.Col([
                    dbc.Label("Rolling Window (Years):"),
                    dcc.Dropdown(
                        id="rolling-window",
                        options=[
                            {"label": "1 Year", "value": 1},
                            {"label": "2 Years", "value": 2},
                            {"label": "3 Years", "value": 3},
                            {"label": "5 Years", "value": 5},
                            {"label": "No Rolling Analysis", "value": 0}
                        ],
                        value=0,
                        className="mb-2"
                    )
                ], width=4),
            ], className="mb-3"),

            # Custom Date Range (initially hidden)
            dbc.Collapse([
                dbc.Row([
                    dbc.Col([
                        dbc.Label("Start Date:"),
                        dcc.DatePickerSingle(
                            id="start-date",
                            date=(datetime.now() - timedelta(days=365*5)).strftime("%Y-%m-%d"),
                            display_format="YYYY-MM-DD",
                            className="mb-2"
                        )
                    ], width=6),
                    dbc.Col([
                        dbc.Label("End Date:"),
                        dcc.DatePickerSingle(
                            id="end-date",
                            date=datetime.now().strftime("%Y-%m-%d"),
                            display_format="YYYY-MM-DD",
                            className="mb-2"
                        )
                    ], width=6),
                ], className="mb-3")
            ], id="custom-date-collapse", is_open=False),

            # Calculate Button
            dbc.Row([
                dbc.Col([
                    dbc.Button(
                        "Calculate Allocations",
                        id="calculate-button",
                        color="primary",
                        size="lg",
                        className="w-100"
                    )
                ])
            ]),
        ])
    ], className="mb-4"),

    # Loading Spinner
    dcc.Loading(
        id="loading",
        type="default",
        children=[
            # Results Section
            html.Div(id="results-section")
        ]
    ),

    # Store for results data
    dcc.Store(id="results-store")

], fluid=True)


# Callback to show/hide custom date range
@app.callback(
    Output("custom-date-collapse", "is_open"),
    Input("time-period", "value")
)
def toggle_custom_dates(time_period):
    """Show custom date inputs when 'Custom Range' is selected."""
    return time_period == "CUSTOM"


# Main calculation callback
@app.callback(
    [Output("results-store", "data"),
     Output("error-alert", "children"),
     Output("error-alert", "is_open")],
    Input("calculate-button", "n_clicks"),
    [State("ticker-1", "value"),
     State("ticker-2", "value"),
     State("ticker-3", "value"),
     State("time-period", "value"),
     State("start-date", "date"),
     State("end-date", "date"),
     State("rebalance-frequency", "value"),
     State("rolling-window", "value")],
    prevent_initial_call=True
)
def calculate_allocations(n_clicks, ticker1, ticker2, ticker3, time_period,
                         start_date, end_date, rebalance_freq, rolling_window):
    """Main calculation function."""
    try:
        # Validate inputs
        tickers = [t.strip().upper() for t in [ticker1, ticker2, ticker3] if t]

        if len(tickers) != 3:
            return None, "Please enter exactly 3 ticker symbols.", True

        # Determine date range
        if time_period == "CUSTOM":
            start = start_date
            end = end_date
        elif time_period == "MAX":
            start = None
            end = None
        else:
            years = int(time_period[0])
            end = datetime.now()
            start = (end - timedelta(days=365*years)).strftime("%Y-%m-%d")
            end = end.strftime("%Y-%m-%d")

        # Fetch data
        try:
            price_data, failed = data_fetcher.fetch_data(
                tickers,
                start_date=start,
                end_date=end,
                interval='1wk'
            )

            if failed:
                error_msg = (
                    f"Failed to fetch data for: {', '.join(failed)}. "
                    f"Please check:\n"
                    f"1. Ticker symbols are correct (e.g., AAPL for Apple)\n"
                    f"2. Tickers have data for the selected time period\n"
                    f"3. For UK stocks, use the format: TICKER.L (e.g., BARC.L for Barclays)"
                )
                return None, error_msg, True

            if price_data.empty:
                return None, "No data available for the selected period. Try a different date range or different tickers.", True

        except Exception as fetch_error:
            error_msg = (
                f"Error fetching stock data: {str(fetch_error)}\n\n"
                f"This could be due to:\n"
                f"1. Network connectivity issues\n"
                f"2. Yahoo Finance API temporarily unavailable\n"
                f"3. Invalid ticker symbols\n\n"
                f"Please try again in a few moments or check your ticker symbols."
            )
            return None, error_msg, True

        # Generate allocations
        allocations = allocation_generator.generate_allocations(
            num_assets=3,
            granularity=5
        )

        # Calculate returns
        calculator = PortfolioCalculator(price_data)

        if rolling_window > 0:
            # Use rolling window analysis
            results = calculator.calculate_rolling_returns(
                allocations,
                window_years=rolling_window,
                rebalance_frequency=rebalance_freq
            )
            returns = results['mean']
            returns_std = results['std']
            returns_min = results['min']
            returns_max = results['max']
        else:
            # Single period analysis
            returns = calculator.calculate_portfolio_returns(
                allocations,
                rebalance_frequency=rebalance_freq
            )
            returns_std = np.zeros_like(returns)
            returns_min = returns
            returns_max = returns

        # Create results dataframe
        results_df = pd.DataFrame({
            tickers[0]: (allocations[:, 0] * 100).astype(int),
            tickers[1]: (allocations[:, 1] * 100).astype(int),
            tickers[2]: (allocations[:, 2] * 100).astype(int),
            'Annualized Return (%)': returns.round(2),
        })

        if rolling_window > 0:
            results_df['Std Dev (%)'] = returns_std.round(2)
            results_df['Min (%)'] = returns_min.round(2)
            results_df['Max (%)'] = returns_max.round(2)

        # Sort by return
        results_df = results_df.sort_values('Annualized Return (%)', ascending=False)
        results_df = results_df.reset_index(drop=True)

        # Find equal-weight allocation
        equal_weight = allocation_generator.get_equal_weight_allocation(3)
        equal_weight_calc = calculator.calculate_portfolio_returns(
            equal_weight.reshape(1, -1),
            rebalance_frequency=rebalance_freq
        )[0]

        # Store results
        results_data = {
            'table': results_df.to_dict('records'),
            'columns': [{"name": col, "id": col} for col in results_df.columns],
            'tickers': tickers,
            'equal_weight_return': round(equal_weight_calc, 2),
            'best_return': round(results_df.iloc[0]['Annualized Return (%)'], 2),
            'best_allocation': {
                tickers[0]: int(results_df.iloc[0][tickers[0]]),
                tickers[1]: int(results_df.iloc[0][tickers[1]]),
                tickers[2]: int(results_df.iloc[0][tickers[2]])
            },
            'date_range': f"{price_data.index[0].strftime('%Y-%m-%d')} to {price_data.index[-1].strftime('%Y-%m-%d')}",
            'num_allocations': len(results_df)
        }

        return results_data, "", False

    except Exception as e:
        return None, f"Error: {str(e)}", True


# Callback to display results
@app.callback(
    Output("results-section", "children"),
    Input("results-store", "data")
)
def display_results(results_data):
    """Display calculation results."""
    if not results_data:
        return html.Div()

    # Summary Cards
    summary_cards = dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Best Allocation", className="text-success"),
                    html.H3(f"{results_data['best_return']}%", className="mb-2"),
                    html.P([
                        html.Strong(f"{k}: "),
                        f"{v}% ",
                        html.Br()
                    ] for k, v in results_data['best_allocation'].items())
                ])
            ], className="text-center")
        ], width=6),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Equal-Weight Benchmark", className="text-info"),
                    html.H3(f"{results_data['equal_weight_return']}%", className="mb-2"),
                    html.P(f"33% each asset")
                ])
            ], className="text-center")
        ], width=6),
    ], className="mb-4")

    # Info
    info_text = html.P([
        f"Analyzed {results_data['num_allocations']} different allocations ",
        f"from {results_data['date_range']}"
    ], className="text-muted text-center mb-3")

    # Results Table
    results_table = dash_table.DataTable(
        id="results-table",
        columns=results_data['columns'],
        data=results_data['table'],
        page_size=20,
        sort_action="native",
        filter_action="native",
        style_table={'overflowX': 'auto'},
        style_cell={
            'textAlign': 'center',
            'padding': '10px'
        },
        style_header={
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight': 'bold'
        },
        style_data_conditional=[
            {
                'if': {'row_index': 0},
                'backgroundColor': 'rgba(0, 255, 0, 0.1)',
                'fontWeight': 'bold'
            }
        ],
        export_format="csv",
        export_headers="display"
    )

    return html.Div([
        summary_cards,
        info_text,
        html.H4("All Allocations", className="mb-3"),
        results_table,
        html.P(
            "Click 'Export' button above the table to download results as CSV",
            className="text-muted text-center mt-3"
        )
    ])


if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 8050))
    app.run_server(debug=True, host='0.0.0.0', port=port)
