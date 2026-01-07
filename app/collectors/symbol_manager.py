import aiohttp
import asyncio
from typing import List
from sqlalchemy.future import select
from app.core.config import settings
from app.core.database import AsyncSessionLocal
from app.models.candle import SymbolReference

EXCLUDED_SYMBOLS = {
    'USDT', 'USDC', 'DAI', 'FDUSD', 'TUSD', 'USDP', 'BUSD', 
    'WBTC', 'WETH', 'STETH', 
    'UNI', 'CAKE', 'AAVE', 'CRV' 
}

class SymbolManager:
    """
    Manages the list of symbols to collect and updates DB with metadata.
    """
    def __init__(self):
        self.top_n = settings.TOP_N_COINS
        self.api_url = "https://api.coingecko.com/api/v3/coins/markets"

    async def get_top_symbols(self, currency="usd") -> List[str]:
        params = {
            "vs_currency": currency,
            "order": "market_cap_desc",
            "per_page": 50,
            "page": 1,
            "sparkline": "false"
        }
        
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(self.api_url, params=params) as response:
                    if response.status != 200:
                        return self.get_fallback_symbols()
                    
                    data = await response.json()
                    target_symbols = []
                    
                    async with AsyncSessionLocal() as db_session:
                        for coin in data:
                            symbol = coin['symbol'].upper()
                            if symbol in EXCLUDED_SYMBOLS:
                                continue
                                
                            binance_symbol = f"{symbol}USDT"
                            target_symbols.append(binance_symbol)
                            
                            # Upsert Symbol Metadata
                            await self._update_symbol_metadata(db_session, coin, binance_symbol)
                            
                            if len(target_symbols) >= self.top_n:
                                break
                        
                        await db_session.commit()
                    
                    return target_symbols

            except Exception as e:
                print(f"⚠️ Error fetching top symbols: {e}")
                return self.get_fallback_symbols()

    async def fetch_broad_market_supply(self):
        """
        Fetches supply data for Top 500 coins to calculate Market Indices accurately.
        """
        print("🌍 Fetching supply data for Top 500 coins...")
        params = {
            "vs_currency": "usd",
            "order": "market_cap_desc",
            "per_page": 250, # Max per page usually 250
            "page": 1,
            "sparkline": "false"
        }
        
        async with aiohttp.ClientSession() as session:
            try:
                # Fetch 2 pages to get ~500
                for page in range(1, 3):
                    params["page"] = page
                    async with session.get(self.api_url, params=params) as response:
                        if response.status != 200:
                            break
                        
                        data = await response.json()
                        async with AsyncSessionLocal() as db_session:
                            for coin in data:
                                symbol_pair = f"{coin['symbol'].upper()}USDT"
                                await self._update_symbol_metadata(db_session, coin, symbol_pair)
                            await db_session.commit()
                        
                        # Rate limit safe
                        await asyncio.sleep(1)
                        
                print("✅ Broad market supply data updated.")

            except Exception as e:
                print(f"⚠️ Error fetching broad supply: {e}")

    async def _update_symbol_metadata(self, session, coin_data, symbol_pair):
        stmt = select(SymbolReference).where(SymbolReference.symbol == symbol_pair)
        result = await session.execute(stmt)
        existing = result.scalar_one_or_none()
        
        if existing:
            existing.market_cap_rank = coin_data.get('market_cap_rank', 0)
            existing.circulating_supply = coin_data.get('circulating_supply', 0)
        else:
            new_sym = SymbolReference(
                symbol=symbol_pair,
                base_asset=coin_data['symbol'].upper(),
                quote_asset='USDT',
                market_cap_rank=coin_data.get('market_cap_rank', 0),
                circulating_supply=coin_data.get('circulating_supply', 0),
                is_active=True
            )
            session.add(new_sym)

    def get_fallback_symbols(self) -> List[str]:
        return ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT"]

symbol_manager = SymbolManager()
