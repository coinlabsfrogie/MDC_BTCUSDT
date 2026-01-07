from sqlalchemy import Column, DateTime, String, Float, BigInteger, JSON, Boolean
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Candle(Base):
    __tablename__ = "market_data_1m"

    time = Column(DateTime(timezone=True), primary_key=True, comment="KST or UTC based on config, TimescaleDB Time Column")
    symbol = Column(String(20), primary_key=True)
    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    close = Column(Float)
    volume = Column(Float)
    quote_volume = Column(Float)
    buy_volume = Column(Float, comment="Taker buy base asset volume")
    buy_quote_volume = Column(Float, comment="Taker buy quote asset volume")
    trades_count = Column(BigInteger)
    
    # Optional: order book snapshots
    # order_book_bids = Column(JSON, nullable=True)
    # order_book_asks = Column(JSON, nullable=True)

    def __repr__(self):
        return f"<Candle(time={self.time}, symbol={self.symbol}, close={self.close})>"

# Table for storing the list of symbols to collect
class SymbolReference(Base):
    __tablename__ = "symbols"
    
    symbol = Column(String(20), primary_key=True)
    base_asset = Column(String(10))
    quote_asset = Column(String(10))
    market_cap_rank = Column(BigInteger)
    circulating_supply = Column(Float, comment="Circulating Supply for Market Cap Calculation")
    is_active = Column(Boolean, default=True)
