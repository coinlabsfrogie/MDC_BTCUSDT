import asyncio
from datetime import datetime
from sqlalchemy import select, func
from app.core.database import AsyncSessionLocal
from app.models.candle import Candle, SymbolReference

class MarketIndexCalculator:
    """
    Calculates Total Market Cap Indices based on Top N Coins.
    TOTAL1: Sum of (Price * Supply) for all collected coins.
    TOTAL2: TOTAL1 - BTC Cap.
    TOTAL3: TOTAL2 - ETH Cap.
    """
    
    async def calculate_and_save(self, price_cache: dict):
        """
        Calculates Total Market Cap Indices using cached prices and DB supply.
        """
        if not price_cache:
            return

        async with AsyncSessionLocal() as session:
            # 1. Get All Active Symbols with Supply
            # Use 'circulating_supply > 0' to filter valid ones
            stmt_sym = select(SymbolReference).where(SymbolReference.circulating_supply > 0)
            result_sym = await session.execute(stmt_sym)
            symbols_map = {row.symbol: row for row in result_sym.scalars()}
            
            if not symbols_map:
                print("⚠️ No supply data found for calculation.")
                return

            # 2. Calculate Caps
            total_cap = 0.0
            btc_cap = 0.0
            eth_cap = 0.0
            
            for sym, meta in symbols_map.items():
                price = price_cache.get(sym)
                if price:
                    market_cap = price * meta.circulating_supply
                    total_cap += market_cap
                    
                    if "BTC" in sym:
                        btc_cap = market_cap
                    if "ETH" in sym:
                        eth_cap = market_cap
            
            if total_cap == 0:
                return

            # 3. Calculate Indices
            val_total1 = total_cap
            val_total2 = total_cap - btc_cap
            val_total3 = total_cap - btc_cap - eth_cap
            
            # Simple timestamp: now
            # To be precise, align with nearest minute
            now = datetime.now().replace(second=0, microsecond=0)
            
            indices = [
                ("TOTAL1", val_total1),
                ("TOTAL2", val_total2),
                ("TOTAL3", val_total3)
            ]
            
            print(f"📊 Market Cap: T1={val_total1/1e9:.2f}B, T2={val_total2/1e9:.2f}B, T3={val_total3/1e9:.2f}B")

            # 4. Save as Candles
            for name, val in indices:
                idx_candle = Candle(
                    time=now,
                    symbol=name,
                    open=val, high=val, low=val, close=val,
                    volume=0, quote_volume=0, trades_count=0,
                    buy_volume=0, buy_quote_volume=0
                )
                await session.merge(idx_candle)
            
            await session.commit()

index_calculator = MarketIndexCalculator()
