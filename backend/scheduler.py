"""
scheduler.py — Run ApplyBot on a daily schedule automatically.

Usage:
  python scheduler.py               # Run every day at 9:00 AM
  python scheduler.py --time 08:30  # Custom time
  python scheduler.py --interval 4  # Every 4 hours

Keep this running in background. Use screen/tmux or Task Scheduler (Windows) / cron (Linux/Mac).
"""
import asyncio
import argparse
import schedule
import time
from datetime import datetime
from loguru import logger
from dotenv import load_dotenv
from colorama import init, Fore, Style

load_dotenv()
init(autoreset=True)


def run_bot_sync():
    """Synchronous wrapper to run the async bot."""
    from utils.helpers import load_profile
    from main import run_automation

    logger.info(f"⏰ Scheduled run starting at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    profile = load_profile()
    platforms = [p for p, enabled in profile["platforms"].items() if enabled]
    asyncio.run(run_automation(platforms))


def setup_schedule(run_time: str = "09:00", interval_hours: int = None):
    if interval_hours:
        schedule.every(interval_hours).hours.do(run_bot_sync)
        logger.info(f"📅 Scheduled to run every {interval_hours} hours")
    else:
        schedule.every().day.at(run_time).do(run_bot_sync)
        logger.info(f"📅 Scheduled to run daily at {run_time}")

    print(f"""
{Fore.CYAN}╔══════════════════════════════════════════════╗
║   🕐  ApplyBot Scheduler Running               ║
║   Next run: {schedule.next_run().strftime('%Y-%m-%d %H:%M')}                 ║
║   Press Ctrl+C to stop                         ║
╚══════════════════════════════════════════════╝{Style.RESET_ALL}
""")

    while True:
        schedule.run_pending()
        time.sleep(60)  # Check every minute


def main():
    parser = argparse.ArgumentParser(description="ApplyBot Scheduler")
    parser.add_argument("--time", default="09:00", help="Daily run time in HH:MM format (default: 09:00)")
    parser.add_argument("--interval", type=int, help="Run every N hours instead of daily")
    parser.add_argument("--now", action="store_true", help="Run immediately, then schedule")
    args = parser.parse_args()

    if args.now:
        logger.info("▶ Running immediately before scheduling...")
        run_bot_sync()

    setup_schedule(args.time, args.interval)


if __name__ == "__main__":
    main()
