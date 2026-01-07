# Binance 데이터 수집 및 분석 플랫폼 개발 계획 (Final Revised)

이 문서는 **다중 종목(Top 10~20)**의 실시간 데이터 수집 및 분석을 위한 확장된 아키텍처 계획입니다.

## User Review Required

> [!TIP]
> **API 레이트 리밋 해결책**: 바이낸스 **WebSocket API는 REST API의 '요청 수 제한(Weight)'을 소모하지 않습니다.**
> 따라서 10개~20개 종목의 데이터를 실시간으로 받아오는 것은 **Combined Stream** 기능을 사용하면 기술적으로 전혀 문제가 없으며, API 제한에 걸리지 않습니다.
> _(단, 과거 데이터 조회나 누락 복구 시 사용하는 REST API는 제한이 있으므로, 이를 관리하는 'Global Rate Limiter'를 도입합니다.)_

## Proposed Changes

### 1. 프로젝트 구조 (Project Structure)
(기존 계획 유지)

### 2. 데이터베이스 스키마 (Database Schema)

#### [NEW] [schema_init.py](file:///Users/frogie/개발/FRoGie/MDC_BTCUSDT/app/core/schema_init.py)
- **Symbol Partitioning**: 데이터 양이 20배로 늘어나므로, TimescaleDB의 파티셔닝 전략을 최적화합니다.
- **Reference Table**: `symbols` 테이블을 추가하여 수집 대상 종목 관리 (e.g., `BTCUSDT`, `ETHUSDT`, `SOLUSDT` 등).

### 3. 고성능 데이터 수집 및 종목 관리 (Collectors & Managers)

#### [NEW] [symbol_manager.py](file:///Users/frogie/개발/FRoGie/MDC_BTCUSDT/app/collectors/symbol_manager.py)
- **Top 10 Selection Logic**:
    - CoinMarketCap/CoinGecko API를 연동하여 시가총액 순위 조회.
    - **Filter**: Stablecoins (USDT, USDC, DAI...) 및 DEX Tokens (UNI, CAKE, ILV...) 제외.
    - 상위 10개 종목을 자동으로 선별하여 수집 목록 갱신.

#### [NEW] [collector_engine.py](file:///Users/frogie/개발/FRoGie/MDC_BTCUSDT/app/collectors/collector_engine.py)
- **Top 10 Crypto Collector**: 선별된 메이저 종목은 `kline_1m` 정밀 데이터 수집.
- **Global Ticker Collector**: `!miniTicker@arr` 스트림을 사용하여 **바이낸스 전 종목**의 실시간 가격 수신 (TOTAL 지수 산출용).
- **DXY Collector**: `yfinance`...

#### [NEW] [market_index_calculator.py](file:///Users/frogie/개발/FRoGie/MDC_BTCUSDT/app/processors/market_index_calculator.py)
- **Binance Total Indices (Real)**:
    - Global Ticker Stream의 전 종목 가격 + Symbol Manager가 수집한 Top 500 유통량(Supply).
    - **Total1**: Top 500 Market Cap 합산 (전체 시장의 99% 커버).
    - **Total2**: Total1 - BTC Cap.
    - **Total3**: Total1 - BTC Cap - ETH Cap.

#### [NEW] [rate_limiter.py](file:///Users/frogie/개발/FRoGie/MDC_BTCUSDT/app/core/rate_limiter.py)
- **Token Bucket Algorithm**: REST API 사용 시(Gap 채우기, 초기 데이터 로딩) 분당 가중치(Weight)를 넘지 않도록 제어하는 중앙 관리자를 둡니다.
- **Priority Queue**: 중요 종목(BTC, ETH)의 누락을 우선적으로 복구하도록 스케줄링합니다.

### 4. 확장된 지표 및 타임프레임 (Expanded Analytics)

- 20개 종목 x 6개 타임프레임 = **120개의 실시간 차트 데이터**가 지속적으로 생성됩니다.
- TimescaleDB의 **Continuous Aggregates**가 이 부하를 효율적으로 처리해줄 것입니다.

## Verification Plan

### Automated Tests
- **Multi-Symbol Stress Test**: 가상의 데이터 제너레이터로 20개 종목 데이터를 쏟아부었을 때 DB 처리 속도 측정.
- **Rate Limiter Test**: 단시간에 많은 REST 요청을 시도했을 때, 설정된 임계값(예: 1000 weight/min)에서 정확히 대기(Throttle)하는지 테스트.

### Manual Verification
- **Correlation Check**: 수집된 BTC와 ETH의 가격 움직임이 실제 시장 상황과 동기화되어 움직이는지 차트 비교.
