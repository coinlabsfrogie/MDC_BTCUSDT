import yfinance as yf
import pandas as pd
import asyncio
from datetime import datetime, timedelta
from app.core.database import AsyncSessionLocal
from app.models.candle import Candle
from sqlalchemy.future import select

class DXYCollector:
    """
    Collects DXY (US Dollar Index) data.
    Symbol in yfinance is usually 'DX-Y.NYB' or 'DX=F' (Future). 
    'DX-Y.NYB' is the index itself.
    """
    def __init__(self):
        self.symbol_yf = "DX-Y.NYB"
        self.symbol_db = "DXY"
        self.interval = "1m"

    async def fetch_latest(self):
        """
        Fetches the latest 1m candle for DXY.
        Note: yfinance 1m data has limitations (last 7 days).
        """
        print(f"💵 Fetching DXY data...")
        try:
            # yfinance is synchronous, run in executor
            loop = asyncio.get_event_loop()
            df = await loop.run_in_executor(None, self._download_dxy)
            
            if df.empty:
                print("⚠️ DXY Data empty.")
                return

            await self._save_to_db(df)
            print(f"✅ DXY Data updated: {len(df)} candles.")
            
        except Exception as e:
            print(f"⚠️ DXY Collection Error: {e}")

    def _download_dxy(self):
        # Fetch last 1 day to be safe, valid 1m interval
        return yf.download(tickers=self.symbol_yf, period="1d", interval="1m", progress=False)

    async def _save_to_db(self, df: pd.DataFrame):
        async with AsyncSessionLocal() as session:
            for index, row in df.iterrows():
                # yfinance index is Datetime
                ts = index.to_pydatetime()
                
                # Check duplication (Basic check, or rely on DB upsert if implemented)
                # For high performance, we might batch this. 
                # Here we do simple check or merge.
                
                stmt = select(Candle).where(Candle.time == ts, Candle.symbol == self.symbol_db)
                result = await session.execute(stmt)
                existing = result.scalar_one_or_none()
                
                if not existing:
                    candle = Candle(
                        time=ts,
                        symbol=self.symbol_db,
                        open=float(row['Open']),
                        high=float(row['High']),
                        low=float(row['Low']),
                        close=float(row['Close']),
                        volume=float(row['Volume']),
                        # DXY doesn't have these, set 0
                        quote_volume=0,
                        buy_volume=0,
                        buy_quote_volume=0,
                        trades_count=0
                    )
                    session.add(candle)
            
            await session.commit()

dxy_collector = DXYCollector()
