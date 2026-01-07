import asyncio
import json
import logging
import websockets
from datetime import datetime
from app.core.config import settings
from app.core.database import AsyncSessionLocal
from app.models.candle import Candle
from app.collectors.symbol_manager import symbol_manager
from app.collectors.dxy_collector import dxy_collector
from app.collectors.gap_filler import gap_filler
from app.processors.market_index_calculator import index_calculator

# Logging setup
logger = logging.getLogger("collector")
logging.basicConfig(level=logging.INFO)

class BinanceCollector:
    """
    Real-time Binance Data Collector using WebSocket Combined Streams.
    Collects: Kline (1m)
    Future extensions: AggTrades, Depth
    """
    def __init__(self):
        self.base_ws_url = "wss://stream.binance.com:9443/stream?streams="
        self.running = False
        self.session = None
        self.price_cache = {} # Cache for real-time prices (Global Ticker)

    async def start(self):
        self.running = True
        
        # Start Background Tasks
        asyncio.create_task(self._periodic_task_loop())
        
        while self.running:
            try:
                # 1. Get Target Symbols
                symbols = await symbol_manager.get_top_symbols()
                if not symbols:
                    logger.warning("No symbols found. Retrying in 10s...")
                    await asyncio.sleep(10)
                    continue

                # 2. Build Stream URL
                # format: <symbol>@kline_1m
                streams = [f"{s.lower()}@kline_1m" for s in symbols]
                
                # Add Global Mini Ticker for Index Calculation
                streams.append("!miniTicker@arr")
                
                stream_string = "/".join(streams)
                url = f"{self.base_ws_url}{stream_string}"
                
                logger.info(f"🔌 Connecting to Binance WebSocket for {len(symbols)} symbols...")
                
                async with websockets.connect(url) as ws:
                    logger.info("✅ WebSocket Connected!")
                    
                    while self.running:
                        msg = await ws.recv()
                        await self._process_message(msg)

            except websockets.exceptions.ConnectionClosed:
                logger.warning("⚠️ WebSocket Connection Closed. Reconnecting...")
                await asyncio.sleep(2)
            except Exception as e:
                logger.error(f"💥 Critical Error in Collector: {e}")
                await asyncio.sleep(5)

                await asyncio.sleep(5)

    async def _periodic_task_loop(self):
        """
        Runs tasks that don't need sub-second real-time (DXY, Indices, GapCheck).
        """
        logger.info("🕰 Starting Periodic Tasks...")
        while self.running:
            try:
                # 0. Broad Supply Update (Every 6 hours is enough, but initially run or every 1h)
                # To avoid spamming, we can check time or use a counter.
                # For demo, let's say we assume it's done or run once on start.
                if datetime.now().minute == 0: # Every hour
                    await symbol_manager.fetch_broad_market_supply()
                    
                # 1. Fetch DXY (Every 1m)
                await dxy_collector.fetch_latest()
                
                # 2. Calculate Indices (Every 1m)
                # Pass the latest price cache from collector
                await index_calculator.calculate_and_save(self.price_cache)
                
                # 3. Gap Check
                # await gap_filler.run_check_cycle() 
                
                # Wait for next minute
                now = datetime.now()
                sleep_seconds = 60 - now.second
                await asyncio.sleep(sleep_seconds)
                
            except Exception as e:
                logger.error(f"⚠️ Periodic Task Error: {e}")
                await asyncio.sleep(10)

    async def _process_message(self, msg: str):
        """
        Parse JSON message and save to DB.
        """
        try:
            data = json.loads(msg)
            payload = data.get('data', {})
            stream_name = data.get('stream', '')
            
            # Key check for Kline
            if 'k' in payload:
                kline = payload['k']
                is_closed = kline['x']
                
                symbol = kline['s']
                ts = datetime.fromtimestamp(kline['t'] / 1000.0)
                
                async with AsyncSessionLocal() as session:
                    candle = Candle(
                        time=ts,
                        symbol=symbol,
                        open=float(kline['o']),
                        high=float(kline['h']),
                        low=float(kline['l']),
                        close=float(kline['c']),
                        volume=float(kline['v']),
                        quote_volume=float(kline['q']),
                        trades_count=int(kline['n']),
                        buy_volume=float(kline['V']),
                        buy_quote_volume=float(kline['Q'])
                    )
                    await session.merge(candle)
                    await session.commit()
            
            # Key check for Mini Ticker (Array)
            elif isinstance(payload, list) and stream_name == '!miniTicker@arr':
                for ticker in payload:
                    # Sync to Price Cache for Index Calculator
                    s = ticker['s'] # Symbol
                    c = float(ticker['c']) # Close Price
                    self.price_cache[s] = c

        except Exception as e:
            logger.error(f"Error processing message: {e}")

collector = BinanceCollector()
