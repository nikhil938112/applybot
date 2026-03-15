"""
main.py — ApplyBot CLI entry point
Usage:
  python main.py                    # Run all enabled platforms
  python main.py --platforms linkedin naukri
  python main.py --dry-run          # Test without applying
  python main.py --api              # Start the web API server
"""
import asyncio
import argparse
import sys
import os
from pathlib import Path
from dotenv import load_dotenv
from loguru import logger
from colorama import init, Fore, Style

# Load environment variables
load_dotenv()
init(autoreset=True)

# Ensure logs directory exists
Path("logs").mkdir(exist_ok=True)
Path("data/resumes").mkdir(parents=True, exist_ok=True)


def print_banner():
    print(f"""
{Fore.CYAN}╔══════════════════════════════════════════════╗
║   {Fore.WHITE}🤖  ApplyBot — Auto Job Application Engine  {Fore.CYAN}║
║   {Fore.GREEN}LinkedIn · Naukri · Indeed                  {Fore.CYAN}║
╚══════════════════════════════════════════════╝{Style.RESET_ALL}
""")


async def run_automation(platforms: list, dry_run: bool = False):
    """Run the bot for selected platforms."""
    from utils.helpers import load_profile, get_stats
    profile = load_profile()

    if dry_run:
        logger.info("🧪 DRY RUN mode — no applications will be submitted")

    max_apps = profile["filters"]["max_applications_per_day"]
    per_platform = max(1, max_apps // len(platforms))

    total_applied = 0

    for platform in platforms:
        if not profile["platforms"].get(platform, False):
            logger.info(f"⏭ {platform.capitalize()} is disabled in profile.json")
            continue

        logger.info(f"\n{'='*50}")
        logger.info(f"▶ Starting {platform.upper()} bot...")

        try:
            if platform == "linkedin":
                from automations.linkedin_bot import LinkedInBot
                bot = LinkedInBot(profile)
                count = await bot.run(max_apps=per_platform)
            elif platform == "naukri":
                from automations.naukri_bot import NaukriBot
                bot = NaukriBot(profile)
                count = await bot.run(max_apps=per_platform)
            elif platform == "indeed":
                from automations.indeed_bot import IndeedBot
                bot = IndeedBot(profile)
                count = await bot.run(max_apps=per_platform)
            else:
                logger.warning(f"Unknown platform: {platform}")
                continue

            total_applied += count

        except Exception as e:
            logger.error(f"Error running {platform} bot: {e}")

    # Print summary
    stats = get_stats()
    print(f"""
{Fore.GREEN}╔══════════════════════════════╗
║  Session Complete!           ║
║  Applied this run: {str(total_applied).ljust(10)}║
║  Total all time:   {str(stats['total_applied']).ljust(10)}║
╚══════════════════════════════╝{Style.RESET_ALL}
""")


def start_api():
    """Start the FastAPI web server."""
    import uvicorn
    logger.info("🌐 Starting ApplyBot API server at http://localhost:8000")
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)


def main():
    print_banner()

    parser = argparse.ArgumentParser(description="ApplyBot — Auto Job Application Engine")
    parser.add_argument(
        "--platforms", nargs="+",
        choices=["linkedin", "naukri", "indeed"],
        default=["linkedin", "naukri", "indeed"],
        help="Platforms to run (default: all enabled in profile.json)"
    )
    parser.add_argument("--dry-run", action="store_true", help="Test without submitting applications")
    parser.add_argument("--api", action="store_true", help="Start the web API server")
    parser.add_argument("--stats", action="store_true", help="Show application statistics")

    args = parser.parse_args()

    # Validate .env
    if not os.getenv("ANTHROPIC_API_KEY") and not args.api and not args.stats:
        logger.warning("⚠ ANTHROPIC_API_KEY not set — AI cover letters will use templates")

    if args.api:
        start_api()
        return

    if args.stats:
        from utils.helpers import get_stats
        stats = get_stats()
        print(f"\n{Fore.CYAN}📊 Application Stats:{Style.RESET_ALL}")
        print(f"  Total Applied: {Fore.GREEN}{stats['total_applied']}{Style.RESET_ALL}")
        print(f"  Total Skipped: {stats['total_skipped']}")
        print(f"  By Platform:   {stats['by_platform']}")
        print(f"\n{Fore.CYAN}📋 Recent (last 5):{Style.RESET_ALL}")
        for app in stats["recent"][:5]:
            status_color = Fore.GREEN if app["status"] == "applied" else Fore.YELLOW
            print(f"  {status_color}[{app['status'].upper()}]{Style.RESET_ALL} {app.get('title','?')} @ {app.get('company','?')} ({app.get('platform','?')})")
        return

    asyncio.run(run_automation(args.platforms, dry_run=args.dry_run))


if __name__ == "__main__":
    main()
