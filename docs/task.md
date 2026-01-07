# Project Tasks

- [x] **Phase 1: Project Initialization & Planning** <!-- id: 0 -->
    - [x] Project structure setup (Python, version control)
    - [x] Dependency management setup (poetry or pip)
    - [x] Initial architectural design (Data flow, DB choice)

- [x] **Phase 2: Data Collection Module (Real-time & Robust)** <!-- id: 1 -->
    - [x] **Symbol Manager**: Auto-fetch Top 10 (Exclude Stable/DEX)
    - [x] **Symbol Manager**: Extend to fetch Supply for Top 500 (For Index Calc)
    - [x] **DXY Collector**: Integration with yfinance/AlphaVantage
    - [x] Real-time WebSocket Client (Top 10 Kline + Global MiniTicker + DXY)
    - [x] Global Rate Limit Governor (Token Bucket for REST API)
    - [x] Automatic Gap Filler (Prioritized Queue)
    - [x] Data validation & normalization logic

- [x] **Phase 3: Database Implementation** <!-- id: 2 -->
    - [x] Database schema design (TimescaleDB or similar optimized for time-series)
    - [x] **Schema**: Support for Market Indices (Total1/2/3, DXY)
    - [/] Data insertion & storage optimization (Verified in Integration Test)
    - [ ] Historical data backfilling script

- [ ] **Phase 4: Data Processing & Aggregation Engine** <!-- id: 3 -->
    - [/] **Index Engine**: Real-time Calculation of Total 1/2/3 (Using Global Ticker)
    - [/] TimescaleDB Continuous Aggregates Setup (5m, 15m, 1h, 4h, 12h, 1d)
    - [ ] Real-time Materialized View Refresh Policy logic
    - [ ] Data consistency checks

- [ ] **Phase 5: Indicator Calculation Engine** <!-- id: 4 -->
    - [ ] Porting TradingView indicators to Python (Pandas/TA-Lib)
    - [ ] New indicator development framework
    - [ ] Batch calculation for historical data

- [ ] **Phase 6: Search & Analytics Core** <!-- id: 5 -->
    - [ ] Condition search engine (Screening)
    - [ ] Pattern recognition logic

- [ ] **Phase 7: Web Service Backend (API)** <!-- id: 6 -->
    - [ ] API design (FastAPI recommended)
    - [ ] User authentication & authorization
    - [ ] Data endpoints implementation

- [ ] **Phase 8: Web Service Frontend** <!-- id: 7 -->
    - [ ] UI/UX Design
    - [ ] Dashboard implementation
    - [ ] Charting integration (TradingView Lightweight Charts or similar)

- [ ] **Phase 9: Deployment & Monetization** <!-- id: 8 -->
    - [ ] Production deployment setup (Docker, CI/CD)
    - [ ] Payment gateway integration
