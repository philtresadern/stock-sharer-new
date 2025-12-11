# Portfolio Allocation Simulator - Design Document

## Project Overview

An online Python application that simulates portfolio performance by computing returns across randomly selected asset allocations for user-specified stocks/funds over a chosen timeframe.

## Core Requirements

### Specified Requirements
- [ ] Accept 3 stock/fund ticker symbols as input
- [ ] Generate multiple random asset allocations that sum to 100%
- [ ] Compute returns for each allocation
- [ ] User-selectable timeframe for historical data
- [ ] Web-based interface

### Additional Requirements to Define

#### Application Type
**Question:** What type of web application do you prefer?
- [ ] Simple web form (Flask/FastAPI + HTML/CSS/JS)
- [ ] Interactive dashboard (Streamlit/Dash)
- [ ] Full-stack SPA (React/Vue frontend + FastAPI backend)
- [ ] Other: _______________

**Your Answer:**
Interactive dashboard

---

#### Number of Simulations
**Question:** How many random allocations should be generated?
- [ ] Fixed number (specify): _______________
- [ ] User-configurable (with min/max limits)
- [ ] Based on granularity (e.g., 5% increments = 231 combinations)

**Your Answer:**
based on granularity

---

#### Allocation Constraints
**Question:** What constraints on allocations?
- [ ] Any random split (including 0% in some assets)
- [ ] Minimum allocation per asset (e.g., each must be ≥5%)
- [ ] Maximum allocation per asset (e.g., no more than 80% in one)
- [ ] Equal-weight as baseline included: Yes / No

**Your Answer:**
any random split

---

#### Return Metrics
**Question:** Which return metrics should be calculated?
- [ ] Total return (%)
- [ ] Annualized return (%)
- [ ] Volatility (standard deviation)
- [ ] Sharpe ratio
- [ ] Maximum drawdown
- [ ] Best/worst month or year
- [ ] Other: _______________

**Your Answer:**
annualized return

---

#### Timeframe Options
**Question:** What timeframe options for users?
- [ ] Predefined periods (1Y, 3Y, 5Y, 10Y, Max)
- [ ] Custom date range picker
- [ ] Both predefined and custom
- [ ] Rolling periods (e.g., all 5-year windows)

**Your Answer:**
predefined and custom. I would also like to sample many time periods to get the distribution of returns.

---

#### Data Frequency
**Question:** What frequency for price data?
- [ ] Daily (most accurate, slower to process)
- [ ] Weekly (balanced)
- [ ] Monthly (faster, less granular)
- [ ] User-selectable

**Your Answer:**
weekly

---

#### Rebalancing Assumptions
**Question:** Should allocations be rebalanced during the period?
- [ ] Buy-and-hold (no rebalancing)
- [ ] Periodic rebalancing (monthly/quarterly/annually)
- [ ] User-selectable rebalancing frequency
- [ ] Threshold-based rebalancing (when drift > X%)

**Your Answer:**
user-selectable

---

## Technical Architecture

### Data Source
**Question:** Which data source for stock prices?
- [ ] Yahoo Finance (free, via yfinance library)
- [ ] Alpha Vantage (API key required, free tier available)
- [ ] IEX Cloud (API key required, paid)
- [ ] Polygon.io (API key required, paid)
- [ ] Other: _______________

**Your Answer:**
yahoo finance

**Question:** Should data be cached to reduce API calls?
- [ ] Yes, cache for X hours/days: _______________
- [ ] No, always fetch fresh data

**Your Answer:**
yes

---

### Web Framework
**Question:** Preferred Python web framework?
- [ ] Streamlit (fastest prototyping, limited customization)
- [ ] Dash/Plotly (interactive dashboards, good for data apps)
- [ ] Flask (lightweight, full control)
- [ ] FastAPI (modern, fast, API-first)
- [ ] Django (full-featured, might be overkill)

**Your Answer:**
dash/plotly

---

### Output Visualization
**Question:** How should results be displayed?
- [ ] Table of all allocations with metrics
- [ ] Efficient frontier chart (return vs. risk)
- [ ] Bar chart comparing allocations
- [ ] Interactive 3D plot (allocation vs. metrics)
- [ ] Top N allocations only
- [ ] Export to CSV/Excel

**Your Answer:**
table of all allocations with option to export to csv

---

### Performance Considerations
**Question:** Expected usage patterns?
- [ ] Personal use (1-10 users)
- [ ] Small team (10-100 users)
- [ ] Public website (100+ concurrent users)

**Your Answer:**
personal use

**Question:** Should calculations run asynchronously?
- [ ] Yes, show loading indicator during computation
- [ ] No, blocking is acceptable
- [ ] Depends on framework choice

**Your Answer:**
yes

---

## User Interface Design

### Input Form Elements
- Ticker symbol inputs (3 fields with validation)
- Timeframe selector (dropdown or date pickers)
- Number of simulations (if user-configurable)
- Submit button

### Output Display
**Question:** What information should be prominently displayed?
- [ ] Best allocation (highest return)
- [ ] Lowest risk allocation
- [ ] Best risk-adjusted return (Sharpe ratio)
- [ ] Equal-weight benchmark
- [ ] All allocations ranked by: _______________

**Your Answer:**
best allocation and equal weight benchmark

---

### Error Handling
**Question:** How should errors be handled?
- Invalid ticker symbols: _______________
- Insufficient historical data: _______________
- API failures/rate limits: _______________
- Mismatched date ranges: _______________

**Your Answer:**
Display the error in a banner at the top of the page

---

## Advanced Features (Future Enhancements)

**Question:** Which features are important for future versions?
- [ ] Support for 4+ assets
- [ ] Include transaction costs/fees
- [ ] Tax considerations (tax-loss harvesting)
- [ ] Dollar-cost averaging simulation
- [ ] Compare with benchmark indices (S&P 500)
- [ ] Save/share simulation results
- [ ] Historical backtesting with walk-forward analysis
- [ ] Monte Carlo simulation for future projections
- [ ] Dividend reinvestment options

**Your Answer:**
Support for 4+ assets
Save/share simulation results

---

## Implementation Plan

### Phase 1: Core Functionality (MVP)
1. Set up project structure and dependencies
2. Implement data fetching from chosen API
3. Create allocation generation logic
4. Build return calculation engine
5. Develop basic web interface
6. Add input validation

### Phase 2: Visualization & UX
1. Add charts/graphs for results
2. Improve UI/UX design
3. Add error handling and user feedback
4. Implement data caching

### Phase 3: Advanced Features
1. Additional metrics and statistics
2. Export functionality
3. Performance optimization
4. Advanced visualization options

### Phase 4: Deployment
1. Testing and bug fixes
2. Documentation
3. Deployment to chosen platform

---

## Technology Stack (To Be Confirmed)

### Backend
- Python 3.x
- Web Framework: _______________
- Data Source Library: _______________
- Numerical Computing: NumPy, Pandas
- Date Handling: datetime, dateutil

### Calculations
- Portfolio metrics: Custom implementation or libraries like PyPortfolioOpt
- Statistical analysis: SciPy, statsmodels

### Frontend/Visualization
- Charting: Plotly, Matplotlib, Altair, or Chart.js
- UI Framework: _______________

### Deployment
**Question:** Where will this be hosted?
- [ ] Local development only
- [ ] Heroku (easy, free tier available)
- [ ] AWS (EC2/Lambda/Elastic Beanstalk)
- [ ] Google Cloud Platform (App Engine/Cloud Run)
- [ ] Azure
- [ ] Streamlit Cloud (if using Streamlit)
- [ ] Docker container on: _______________
- [ ] Other: _______________

**Your Answer:**
heroku

---

## Security Considerations

**Question:** Are there security concerns?
- [ ] No authentication needed (public tool)
- [ ] Basic password protection
- [ ] User accounts with saved simulations
- [ ] API rate limiting to prevent abuse

**Your Answer:**
no authentication required

---

## Data Privacy

**Question:** Will any user data be stored?
- [ ] No data persistence
- [ ] Session-based storage only
- [ ] Database for saved simulations
- [ ] Anonymous usage analytics

**Your Answer:**
session-based storage only

---

## Testing Strategy

### Unit Tests
- Allocation generation logic
- Return calculation accuracy
- Data validation functions

### Integration Tests
- API data fetching
- End-to-end simulation workflow

### User Acceptance Testing
- UI/UX testing with sample users
- Performance testing with various inputs

---

## Success Metrics

**Question:** How will you measure success?
- [ ] Accurate return calculations
- [ ] Response time < X seconds: _______________
- [ ] User satisfaction
- [ ] Number of simulations run
- [ ] Other: _______________

**Your Answer:**
accurate return calculations

---

## Project Timeline

**Question:** What is your target timeline?
- MVP completion date: _______________
- Full feature set completion: _______________
- Available time per week: _______________ hours

**Your Answer:**
MVP by the end of the day. Full features by the weekend.

---

## Open Questions & Decisions Needed

1. **Asset Types:** Should the tool support only stocks, or also ETFs, mutual funds, bonds, crypto?
   - **Answer:**
   stocks, etfs, mutual funds and bonds only

2. **Dividends:** Should dividend payments be included in return calculations?
   - **Answer:**
   no

3. **Currency:** Support for international stocks in different currencies?
   - **Answer:**
   GBP

4. **Benchmark Comparison:** Should results compare against a benchmark (e.g., S&P 500)?
   - **Answer:**
   no

5. **Risk-Free Rate:** For Sharpe ratio calculation, what risk-free rate to use?
   - **Answer:**
   not applicable

6. **Mobile Responsiveness:** Should the UI work well on mobile devices?
   - **Answer:**
   not applicable

7. **API Keys:** Are you comfortable managing API keys if required by data source?
   - **Answer:**
   yes

8. **Cost Budget:** Any budget constraints for paid APIs or hosting?
   - **Answer:**
   use free tiers only

---

## Notes & Additional Requirements

(Use this section for any additional thoughts, requirements, or constraints)


---

## Next Steps

Once you've filled in the answers above:
1. Review and validate all design decisions
2. Set up development environment
3. Create project structure and dependencies (requirements.txt)
4. Begin Phase 1 implementation
5. Iterate based on testing and feedback

---

**Document Version:** 1.0
**Created:** 2025-12-11
**Last Updated:** 2025-12-11
