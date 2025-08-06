"""
Internship Scraper with deterministic platform order.

This module provides a structured way to scrape internships from multiple platforms
in a specific, deterministic order.
"""
import logging
from typing import List, Dict, Optional, TypedDict, Literal
from dataclasses import dataclass, asdict, is_dataclass
import json
from datetime import datetime
from pathlib import Path
import os

# Suppress tokenizer warnings
os.environ["TOKENIZERS_PARALLELISM"] = "false"

from .job_scraper import JobScraper

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Define platform types for type safety
PlatformType = Literal['linkedin', 'internshala', 'indeed']

@dataclass
class ScrapingConfig:
    """Configuration for the scraping process."""
    scraping_order: List[PlatformType] = None
    keywords: List[str] = None
    location: str = "Remote"
    max_results: int = 100
    
    def __post_init__(self):
        """Set default values if not provided."""
        if self.scraping_order is None:
            self.scraping_order = ["linkedin", "internshala", "indeed"]
        if self.keywords is None:
            self.keywords = ["internship", "software", "data", "engineering"]

class ScrapingResult(TypedDict):
    """Structure for storing scraping results."""
    platform: str
    timestamp: str
    success: bool
    count: int
    error: Optional[str]
    data: List[Dict]

class InternshipScraper:
    """A deterministic internship scraper that processes platforms in a fixed order.
    
    The scraper enforces the following order:
    1. LinkedIn
    2. Internshala
    3. Indeed
    """
    
    def __init__(self, config: Optional[ScrapingConfig] = None, ai_agents=None, resume_embedding=None):
        """
        Initialize the InternshipScraper.
        
        Args:
            config: Optional configuration object. If not provided, defaults will be used.
            ai_agents: Instance of AIAgents class for generating embeddings
            resume_embedding: Pre-computed embedding of the resume
        """
        self.config = config or ScrapingConfig()
        self.job_scraper = JobScraper()
        self.ai_agents = ai_agents
        self.resume_embedding = resume_embedding
        self.results: Dict[PlatformType, ScrapingResult] = {}
        
        # Validate scraping order
        self._validate_scraping_order()
    
    def _validate_scraping_order(self):
        """Validate that the scraping order contains only supported platforms."""
        supported_platforms = {'linkedin', 'internshala', 'indeed'}
        for platform in self.config.scraping_order:
            if platform not in supported_platforms:
                raise ValueError(f"Unsupported platform in scraping order: {platform}")
    
    def scrape_platform(self, platform: PlatformType) -> ScrapingResult:
        """
        Scrape a single platform.
        
        Args:
            platform: The platform to scrape
            
        Returns:
            ScrapingResult with the results of the operation
        """
        logger.info(f"🔍 Starting scrape: {platform.capitalize()}")
        result: ScrapingResult = {
            'platform': platform,
            'timestamp': datetime.utcnow().isoformat(),
            'success': False,
            'count': 0,
            'error': None,
            'data': []
        }
        
        try:
            # Common arguments for all platforms
            common_args = {
                'keywords': self.config.keywords,
                'ai_agents': self.ai_agents,
                'resume_embedding': self.resume_embedding
            }
            
            # Platform-specific arguments
            platform_args = {
                'linkedin': {
                    'location': self.config.location,
                },
                'internshala': {
                    # No additional arguments beyond common ones
                },
                'indeed': {
                    'location': self.config.location,
                }
            }
            
            # Get the appropriate method and combine arguments
            method_map = {
                'linkedin': self.job_scraper.scrape_linkedin_internships,
                'internshala': self.job_scraper.scrape_internshala_internships,
                'indeed': self.job_scraper.scrape_indeed_internships
            }
            
            # Combine common and platform-specific arguments
            method_args = {**common_args, **platform_args.get(platform, {})}
            
            # Call the appropriate method with combined arguments
            scraped_data = method_map[platform](**method_args)
            
            # Limit results if needed
            if self.config.max_results and len(scraped_data) > self.config.max_results:
                scraped_data = scraped_data[:self.config.max_results]
            
            result.update({
                'success': True,
                'count': len(scraped_data),
                'data': scraped_data
            })
            
            logger.info(f"✅ Completed scrape: {platform.capitalize()} "
                       f"(found {len(scraped_data)} internships)")
            
        except Exception as e:
            error_msg = str(e)
            result.update({
                'success': False,
                'error': error_msg,
                'data': []
            })
            logger.error(f"❌ Failed to scrape {platform}: {error_msg}", exc_info=True)
        
        return result
    
    def scrape_all(self) -> Dict[PlatformType, ScrapingResult]:
        """
        Scrape all platforms in the configured order.
        
        Returns:
            Dictionary mapping platform names to their scraping results
        """
        self.results = {}
        
        for platform in self.config.scraping_order:
            result = self.scrape_platform(platform)
            self.results[platform] = result
            
            # Add a small delay between platforms
            if platform != self.config.scraping_order[-1]:
                self.job_scraper.human_delay(min_sec=5, max_sec=10)
        
        return self.results
    
    def save_results(self, output_dir: str = "scraping_results"):
        """
        Save scraping results to JSON files.
        
        Args:
            output_dir: Directory to save the results
        """
        if not self.results:
            logger.warning("No results to save. Run scrape_all() first.")
            return
        
        # Create output directory if it doesn't exist
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Convert results to a serializable format
        def convert_to_serializable(obj):
            if is_dataclass(obj):
                return {k: convert_to_serializable(v) for k, v in asdict(obj).items()}
            elif isinstance(obj, (list, tuple)):
                return [convert_to_serializable(item) for item in obj]
            elif isinstance(obj, dict):
                return {k: convert_to_serializable(v) for k, v in obj.items()}
            elif isinstance(obj, (str, int, float, bool, type(None))):
                return obj
            else:
                return str(obj)  # Convert other types to string
        
        # Save combined results
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        combined_file = output_path / f"combined_results_{timestamp}.json"
        
        with open(combined_file, 'w', encoding='utf-8') as f:
            serializable_results = {k: convert_to_serializable(v) for k, v in self.results.items()}
            json.dump(serializable_results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"💾 Saved combined results to {combined_file}")
        
        # Save individual platform results
        for platform, result in self.results.items():
            platform_file = output_path / f"{platform}_results_{timestamp}.json"
            with open(platform_file, 'w', encoding='utf-8') as f:
                serializable_result = convert_to_serializable(result)
                json.dump(serializable_result, f, indent=2, ensure_ascii=False)
            logger.debug(f"💾 Saved {platform} results to {platform_file}")


def main():
    """Example usage of the InternshipScraper."""
    from src.ai_agents import AIAgents  # Import AIAgents if needed
    
    # Initialize AI agents (example - replace with actual initialization)
    ai_agents = AIAgents()  # You'll need to implement this class
    resume_embedding = None  # You can pre-compute this
    
    # Example configuration
    config = ScrapingConfig(
        scraping_order=["linkedin", "internshala", "indeed"],
        keywords=["python", "machine learning"],
        location="Remote",
        max_results=5
    )
    
    # Create and run the scraper with AI agents
    scraper = InternshipScraper(config, ai_agents=ai_agents, resume_embedding=resume_embedding)
    results = scraper.scrape_all()
    
    # Save results
    scraper.save_results("scraping_results")
    
    # Print summary
    print("\n=== Scraping Summary ===")
    for platform, result in results.items():
        status = "✅" if result['success'] else "❌"
        print(f"{status} {platform.capitalize()}: {result['count']} internships")
        if not result['success']:
            print(f"   Error: {result['error']}")


if __name__ == "__main__":
    main()
