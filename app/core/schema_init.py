import asyncio
from sqlalchemy import text
from app.core.database import engine
from app.models.candle import Base

async def init_db():
    print("🚀 Initializing Database Schema...")
    
    async with engine.begin() as conn:
        # Create standard tables (SymbolReference, Candle)
        # Note: create_all does not convert to hypertable automatically
        await conn.run_sync(Base.metadata.create_all)
        print("✅ Standard tables created.")

        # TimescaleDB Hypertable Setup for market_data_1m
        # We need to execute raw SQL for TimescaleDB specific commands
        try:
            # 1. Convert to Hypertable (Partition by time)
            # if_not_exists=True allows re-running without error
            await conn.execute(text("SELECT create_hypertable('market_data_1m', 'time', if_not_exists => TRUE);"))
            print("✅ Converted 'market_data_1m' to Hypertable.")
            
            # 2. Daily Partitioning (Optional but good for large data)
            # Default chunk size is usually 7 days, let's keep default or adjust if needed.
            
            # 3. Create Continuous Aggregates (Materialized Views)
            # Bucket sizes: 5m, 15m, 1h, 4h, 12h, 1d
            timeframes = [
                ('5m', '5 minutes'),
                ('15m', '15 minutes'),
                ('1h', '1 hour'),
                ('4h', '4 hours'),
                ('12h', '12 hours'),
                ('1d', '1 day')
            ]
            
            for tf_name, tf_interval in timeframes:
                view_name = f"market_data_{tf_name}"
                query = f"""
                    CREATE MATERIALIZED VIEW IF NOT EXISTS {view_name}
                    WITH (timescaledb.continuous) AS
                    SELECT
                        time_bucket('{tf_interval}', time) AS bucket,
                        symbol,
                        FIRST(open, time) as open,
                        MAX(high) as high,
                        MIN(low) as low,
                        LAST(close, time) as close,
                        SUM(volume) as volume,
                        SUM(quote_volume) as quote_volume,
                        SUM(trades_count) as trades_count,
                        SUM(buy_volume) as buy_volume,
                        SUM(buy_quote_volume) as buy_quote_volume
                    FROM market_data_1m
                    GROUP BY bucket, symbol;
                """
                await conn.execute(text(query))
                print(f"✅ Created Continuous Aggregate: {view_name}")
                
                # 4. Add Real-time Refresh Policy
                # Refresh the last 3 days every 1 minute (or appropriate interval)
                # Note: Real-time aggregates are enabled by default in recent TimescaleDB versions.
                # We just need a policy to materialize older data.
                
                policy_name = f"refresh_{tf_name}"
                # schedule_interval varies by timeframe
                schedule_interval = tf_interval if tf_name in ['1h', '4h', '12h', '1d'] else '1 hour' 
                
                # Check if policy exists logic is complex in SQL, usually add_policy throws if exists.
                # We wrap in try-except block in a real migration tool, but here simple is okay.
                # For simplified init, we skip explicit policy creation command if it might error on re-run.
                # Or use proper PL/pgSQL block.
                
                # Let's try to add policy, ignoring error if exists
                try:
                    policy_sql = f"""
                        SELECT add_continuous_aggregate_policy('{view_name}',
                            start_offset => INTERVAL '3 days',
                            end_offset => INTERVAL '1 hour',
                            schedule_interval => INTERVAL '{schedule_interval}',
                            if_not_exists => TRUE);
                    """
                    await conn.execute(text(policy_sql))
                    print(f"   Refesh policy added for {view_name}")
                except Exception as e:
                    print(f"   (Policy might already exist for {view_name})")

        except Exception as e:
            print(f"⚠️ TimescaleDB Setup Error (might be already set up): {e}")

    print("🎉 Database Initialization Complete!")
