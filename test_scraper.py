"""
Test script for the Internship Scraper
"""
import sys
import os
import logging
from pathlib import Path

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent))

# Suppress tokenizer warnings
os.environ["TOKENIZERS_PARALLELISM"] = "false"

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('test_scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

from src.internship_scraper import InternshipScraper, ScrapingConfig
from src.ai_agents import MultiAgentAI  # Updated import to use MultiAgentAI

class MockMultiAgentAI:
    """Mock MultiAgentAI for testing purposes."""
    
    def generate_embeddings_with_cohere(self, texts):
        """Return dummy embeddings for testing."""
        return [[0.1] * 1024] * len(texts)  # Return a list of dummy embeddings
    
    def calculate_similarity_score(self, embedding1, embedding2):
        """Return a dummy similarity score for testing."""
        return 0.9  # High similarity for testing

def test_internship_scraper():
    """Test the internship scraper with a small set of keywords."""
    try:
        logger.info("🚀 Starting internship scraper test")
        
        # Initialize mock AI agents
        ai_agents = MockMultiAgentAI()
        resume_embedding = [0.1] * 1024  # Dummy embedding
        
        # Create a test configuration
        config = ScrapingConfig(
            scraping_order=["linkedin", "internshala"],  # Test with fewer platforms first
            keywords=["software engineering", "data science"],
            location="Remote",
            max_results=3  # Limit to 3 results per platform for testing
        )
        
        # Initialize the scraper with mock AI agents
        scraper = InternshipScraper(
            config=config,
            ai_agents=ai_agents,
            resume_embedding=resume_embedding
        )
        
        # Run the scraper
        logger.info("🔍 Starting scraping process...")
        results = scraper.scrape_all()
        
        # Save results
        logger.info("💾 Saving results...")
        scraper.save_results("test_results")
        
        # Print summary
        total_internships = sum(r['count'] for r in results.values() if r['success'])
        logger.info(f"✅ Test completed successfully! Found {total_internships} internships in total.")
        
        for platform, result in results.items():
            status = "✅" if result['success'] else "❌"
            logger.info(f"{status} {platform.capitalize()}: {result['count']} internships")
            if not result['success'] and result.get('error'):
                logger.error(f"Error in {platform}: {result['error']}")
        
        return True
    
    except Exception as e:
        logger.error(f"❌ Test failed: {str(e)}", exc_info=True)
        return False

if __name__ == "__main__":
    test_internship_scraper()
