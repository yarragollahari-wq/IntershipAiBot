#!/usr/bin/env python3
"""
Automated Internship Application Bot Runner
This script is designed to be run by cron every 3 hours for automatic internship applications.
"""

import os
import sys
import logging
from datetime import datetime
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.append(str(project_root))
sys.path.append(str(project_root / "src"))

from src.internship_bot import InternshipBot
from config import get_config

def setup_logging():
    """Setup logging for the automation script."""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    log_file = log_dir / f"automation_{datetime.now().strftime('%Y%m%d')}.log"
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    return logging.getLogger(__name__)

def run_automation():
    """Run the automated internship application cycle."""
    logger = setup_logging()
    
    try:
        logger.info("🤖 Starting automated internship application cycle")
        logger.info(f"⏰ Started at: {datetime.now().isoformat()}")
        
        # Initialize the bot
        logger.info("📋 Initializing Internship Bot...")
        bot = InternshipBot()
        
        # Load resume (assuming it's in the project root)
        resume_file = "YARRAGOLLAHARIPRASAD Resume.pdf"
        if not os.path.exists(resume_file):
            logger.error(f"❌ Resume file not found: {resume_file}")
            return False
        
        logger.info(f"📄 Loading resume: {resume_file}")
        bot.load_resume(resume_file)
        
        # Get configuration
        config = get_config()
        keywords = config['default_keywords']
        location = config['default_location']
        
        logger.info(f"🔍 Using keywords: {keywords[:5]}...")  # Show first 5 keywords
        logger.info(f"📍 Location: {location}")
        
        # Run the full cycle
        logger.info("🚀 Starting full application cycle...")
        results = bot.run_full_cycle(keywords, location)
        
        # Log results
        logger.info("📊 Automation Results:")
        logger.info(f"   - Scraped Internships: {results['scraped_internships']}")
        logger.info(f"   - Evaluated Internships: {results['evaluated_internships']}")
        logger.info(f"   - Recommended Internships: {results['recommended_internships']}")
        logger.info(f"   - Applications Made: {results['applications_made']}")
        logger.info(f"   - Successful Applications: {results['successful_applications']}")
        logger.info(f"   - Failed Applications: {results['failed_applications']}")
        
        if results['errors']:
            logger.warning(f"⚠️ Errors encountered: {len(results['errors'])}")
            for error in results['errors'][:3]:  # Log first 3 errors
                logger.error(f"   - {error}")
        
        # Get application summary
        summary = bot.application_tracker.get_applications_summary()
        logger.info(f"📈 Total Applications Tracked: {summary['total_applications']}")
        logger.info(f"✅ Successful: {summary['successful_applications']}")
        logger.info(f"❌ Failed: {summary['failed_applications']}")
        
        logger.info("✅ Automation cycle completed successfully")
        return True
        
    except Exception as e:
        logger.error(f"❌ Automation failed with error: {e}")
        return False
    
    finally:
        logger.info(f"⏰ Finished at: {datetime.now().isoformat()}")

if __name__ == "__main__":
    success = run_automation()
    sys.exit(0 if success else 1) 