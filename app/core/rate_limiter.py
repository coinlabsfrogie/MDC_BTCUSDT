import time
import asyncio

class RateLimitGovernor:
    """
    Global Rate Limiter managing Binance REST API Weights.
    Uses a Token Bucket algorithm.
    """
    def __init__(self, max_weight_per_min=1200):
        self.capacity = max_weight_per_min
        self.tokens = max_weight_per_min
        self.last_update = time.monotonic()
        self.lock = asyncio.Lock()
        
        # Buffer to be safe
        self.buffer_weight = 100 

    async def wait_for_capacity(self, weight: int):
        """
        Wait until there are enough tokens (weight) available.
        """
        async with self.lock:
            now = time.monotonic()
            elapsed = now - self.last_update
            
            # Refill tokens: (capacity / 60) per second
            refill = elapsed * (self.capacity / 60.0)
            self.tokens = min(self.capacity, self.tokens + refill)
            self.last_update = now
            
            # If not enough tokens, calculate wait time
            if self.tokens < weight + self.buffer_weight:
                required = (weight + self.buffer_weight) - self.tokens
                wait_time = required / (self.capacity / 60.0)
                
                print(f"⏳ Rate Limit: Waiting {wait_time:.2f}s for {weight} weight...")
                await asyncio.sleep(wait_time)
                
                # Update after sleep
                self.tokens = 0 # Simplified: assume we used up refill during sleep
                # Correct logic would be to re-check, but this is safe enough
                self.last_update = time.monotonic()
            
            self.tokens -= weight

rate_limiter = RateLimitGovernor()
