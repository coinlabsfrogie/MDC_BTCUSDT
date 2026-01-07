import asyncio
import ccxt.async_support as ccxt
from datetime import datetime
from sqlalchemy import text
from app.core.database import AsyncSessionLocal
from app.core.rate_limiter import rate_limiter
from app.models.candle import Candle

class GapFiller:
    """
    Detects and fills gaps in historical data.
    """
    def __init__(self):
        self.exchange = ccxt.binance()
        self.batch_size = 1000

    async def run_check_cycle(self):
        """
        Main loop to check gaps periodically.
        Checks last 24 hours for missing 1m candles for active symbols.
        """
        print("🕵️ Gap Filler: Starting check cycle...")
        async with AsyncSessionLocal() as session:
            # 1. Get Active Symbols
            # Only check Top 10 + DXY + Indices? 
            # Indices are calculated, so we can't 'fetch' them from Binance. 
            # So only check Binance symbols.
            stmt_sym = text("SELECT symbol FROM symbols WHERE is_active = true")
            result = await session.execute(stmt_sym)
            symbols = [row[0] for row in result.fetchall()]
            
            for symbol in symbols:
                # Check coverage for last 1 hour (demo) or 24 hours
                # Simple check: Count candles. If count < 60 in last hour, we have gaps.
                # More complex: find exact ranges.
                
                # Check last 60 mins
                now = datetime.now()
                start_check = now - asyncio.timedelta(minutes=60)
                
                stmt_cnt = text("SELECT count(*) FROM market_data_1m WHERE symbol = :s AND time >= :t")
                res_cnt = await session.execute(stmt_cnt, {"s": symbol, "t": start_check})
                count = res_cnt.scalar()
                
                if count < 55: # Allow some latency
                    print(f"⚠️ {symbol} has gaps! Found {count}/60 candles. Scheduling fill...")
                    # Fetch last 60 mins
                    start_ts = int(start_check.timestamp() * 1000)
                    end_ts = int(now.timestamp() * 1000)
                    await self.fetch_missing_range(symbol, start_ts, end_ts)
        
        print("🕵️ Gap Filler: Check complete.")

    async def fetch_missing_range(self, symbol, start_ts, end_ts):
        """
        Fetch range from Binance with Rate Limiting.
        """
        weight_cost = 2 
        await rate_limiter.wait_for_capacity(weight_cost)
        
        try:
            # fetch_ohlcv returns list of [time, open, high, low, close, volume]
            klines = await self.exchange.fetch_ohlcv(symbol, '1m', since=start_ts, limit=1000)
            
            if not klines:
                return

            async with AsyncSessionLocal() as session:
                for k in klines:
                    ts = datetime.fromtimestamp(k[0] / 1000.0)
                    # Skip if out of range?? fetch_ohlcv returns from 'since'
                    
                    candle = Candle(
                        time=ts,
                        symbol=symbol,
                        open=k[1], high=k[2], low=k[3], close=k[4],
                        volume=k[5],
                        quote_volume=0, # CCXT regular ohlcv might not have this, extended might
                        trades_count=0,
                        buy_volume=0, buy_quote_volume=0
                    )
                    await session.merge(candle)
                await session.commit()
                print(f"✅ Gap Filled: {symbol} (+{len(klines)} candles)")
                
        except Exception as e:
            print(f"Gap fill error: {e}")
            
    async def close(self):
        await self.exchange.close()

gap_filler = GapFiller()
