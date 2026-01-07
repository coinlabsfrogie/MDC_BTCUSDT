import asyncio
import logging
from app.core.schema_init import init_db
from app.collectors.symbol_manager import symbol_manager
from app.collectors.dxy_collector import dxy_collector
from app.collectors.collector_engine import collector
from app.core.database import AsyncSessionLocal
from sqlalchemy import text

# Configure Logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("VERIFIER")

async def verify_system():
    print("🧪 Starting System Verification (Phase 1-3)...")
    
    # 1. Database & Schema Verification
    print("\n[Step 1] Initializing Database Schema...")
    try:
        await init_db()
        print("✅ Database connection and schema init successful.")
    except Exception as e:
        print(f"❌ Database Init Failed: {e}")
        return

    # 2. Symbol Manager Verification
    print("\n[Step 2] Testing Symbol Manager (Fetch Top 10 + Supply)...")
    try:
        symbols = await symbol_manager.get_top_symbols()
        print(f"✅ Fetched Top {len(symbols)} Symbols: {symbols}")
        
        await symbol_manager.fetch_broad_market_supply()
        print("✅ Broad Supply Data Fetched.")
        
        # Check if stored in DB
        async with AsyncSessionLocal() as session:
            res = await session.execute(text("SELECT count(*) FROM symbols"))
            count = res.scalar()
            print(f"✅ Symbols in DB: {count}")
            
    except Exception as e:
        print(f"❌ Symbol Manager Test Failed: {e}")

    # 3. DXY Verification
    print("\n[Step 3] Testing DXY Collector...")
    try:
        await dxy_collector.fetch_latest()
        print("✅ DXY Data fetch triggered.")
        
        async with AsyncSessionLocal() as session:
            res = await session.execute(text("SELECT count(*) FROM market_data_1m WHERE symbol='DXY'"))
            count = res.scalar()
            print(f"✅ DXY Data in DB: {count} rows")
    except Exception as e:
        print(f"❌ DXY Test Failed: {e}")

    # 4. WebSocket & Real-time Collector Verification
    print("\n[Step 4] Testing Real-time Collector (Running for 15s)...")
    print("   Please wait, connecting to Binance...")
    
    # Run collector in background for 15 seconds
    task = asyncio.create_task(collector.start())
    
    await asyncio.sleep(15)
    
    # Stop collector
    collector.running = False
    await asyncio.sleep(1) # Wait for graceful shutdown (approx)
    task.cancel()
    
    # Validation
    async with AsyncSessionLocal() as session:
        # Check candles
        res = await session.execute(text("SELECT count(*) FROM market_data_1m WHERE symbol != 'DXY' AND symbol NOT LIKE 'TOTAL%'"))
        candle_count = res.scalar()
        print(f"✅ Collected Candles (Crypto): {candle_count}")
        
        # Check Indices (TOTAL1/2/3)
        res_idx = await session.execute(text("SELECT count(*) FROM market_data_1m WHERE symbol LIKE 'TOTAL%'"))
        idx_count = res_idx.scalar()
        print(f"✅ Calculated Indices: {idx_count}")
        
        if candle_count > 0:
            print("\n🎉 SUCCESS: The system is collecting and storing data correctly.")
        else:
            print("\n⚠️ WARNING: No crypto data collected. Check WebSocket connection or empty market hours?")

if __name__ == "__main__":
    try:
        asyncio.run(verify_system())
    except KeyboardInterrupt:
        print("Test stopped.")
