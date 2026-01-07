import asyncio
import argparse
import sys
from app.core.config import settings

def main():
    parser = argparse.ArgumentParser(description=f"{settings.PROJECT_NAME} v{settings.VERSION}")
    parser.add_argument("mode", choices=["server", "collector", "init-db"], help="Mode to run the application in")
    
    args = parser.parse_args()
    
    if args.mode == "init-db":
        from app.core.schema_init import init_db
        asyncio.run(init_db())
    elif args.mode == "collector":
        from app.collectors.collector_engine import collector
        print("🚀 Starting Collector Service...")
        asyncio.run(collector.start())
    elif args.mode == "server":
        import uvicorn
        uvicorn.run("app.web.main:app", host="0.0.0.0", port=8000, reload=True)

if __name__ == "__main__":
    main()
