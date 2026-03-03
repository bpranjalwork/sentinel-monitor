import asyncio
import httpx
from datetime import datetime
from sqlmodel import Session, select
from arq.connections import RedisSettings
from arq import cron
from .database import engine
from .models import Monitor, StatusLog  # <--- Added StatusLog here

async def check_website(ctx, monitor_id: int):
    with Session(engine) as session:
        # 1. Fetch the monitor
        monitor = session.get(Monitor, monitor_id)
        if not monitor:
            print(f"--- ERROR: Monitor {monitor_id} not found ---")
            return

        # 2. Perform the network check
        async with httpx.AsyncClient() as client:
            try:
                # Using a real User-Agent to prevent bot-blocking
                headers = {'User-Agent': 'Mozilla/5.0 SentinelMonitor/1.0'}
                response = await client.get(monitor.url, timeout=10.0, headers=headers)
                current_status = response.status_code
            except Exception as e:
                print(f"--- CONNECTION ERROR for {monitor.url}: {e} ---")
                current_status = 0 # 0 indicates the server is unreachable
            
            # 3. Update the Monitor Snapshot
            monitor.last_status = current_status
            monitor.last_check = datetime.now()
            session.add(monitor)
            
            # 4. Create a NEW Log Entry (Persistence)
            # This saves the history of this specific check
            new_log = StatusLog(
                monitor_id=monitor.id, 
                status_code=current_status,
                timestamp=datetime.now()
            )
            session.add(new_log)
            
            # 5. Commit both changes to PostgreSQL
            session.commit()
            
            print(f"--- SUCCESS: {monitor.url} checked | Status: {current_status} | Logged to DB ---")

async def run_periodic_checks(ctx):
    """Finds all active monitors and queues individual checks for them"""
    with Session(engine) as session:
        statement = select(Monitor).where(Monitor.is_active == True)
        monitors = session.exec(statement).all()
        
        print(f"--- CRON: Scheduling checks for {len(monitors)} monitors ---")
        
        for m in monitors:
            await ctx['redis'].enqueue_job('check_website', m.id)

class WorkerSettings:
    """arq configuration for the background worker"""
    functions = [check_website, run_periodic_checks]
    redis_settings = RedisSettings(host='localhost', port=6379)
    
    # Scheduled to run every minute
    cron_jobs = [
        cron(run_periodic_checks, minute={i for i in range(60)})
    ]