"""
Configuration file for the AI Internship Application Bot
Loads settings from environment variables with fallbacks
"""

import os
from dotenv import load_dotenv
from typing import Dict, Any, Optional

# Load environment variables from .env file if it exists
load_dotenv()

class Config:
    """Application configuration with environment variable fallbacks."""
    
    # AI Model API Keys
    OPENAI_API_KEY: str = os.getenv('OPENAI_API_KEY', '')
    GEMINI_API_KEY: str = os.getenv('GEMINI_API_KEY', '')
    GROQ_API_KEY: str = os.getenv('GROQ_API_KEY', '')
    COHERE_API_KEY: str = os.getenv('COHERE_API_KEY', '')
    OPENROUTER_API_KEY: str = os.getenv('OPENROUTER_API_KEY', '')

    # Job Platform Credentials
    LINKEDIN_EMAIL: str = os.getenv('LINKEDIN_EMAIL', '')
    LINKEDIN_PASSWORD: str = os.getenv('LINKEDIN_PASSWORD', '')
    INTERNSHALA_EMAIL: str = os.getenv('INTERNSHALA_EMAIL', '')
    INTERNSHALA_PASSWORD: str = os.getenv('INTERNSHALA_PASSWORD', '')
    INDEED_EMAIL: str = os.getenv('INDEED_EMAIL', '')
    INDEED_PASSWORD: str = os.getenv('INDEED_PASSWORD', '')

    # Application Settings
    SIMILARITY_THRESHOLD: float = float(os.getenv('SIMILARITY_THRESHOLD', '0.85'))
    APPLICATION_DELAY: int = int(os.getenv('APPLICATION_DELAY', '30'))
    MAX_APPLICATIONS_PER_DAY: int = int(os.getenv('MAX_APPLICATIONS_PER_DAY', '50'))

    # Default search keywords
    DEFAULT_KEYWORDS: list = [
        "internship", "software", "data", "engineering", "development",
        "python", "javascript", "react", "node", "machine learning",
        "frontend", "backend", "full stack", "web development", "programming",
        "computer science", "information technology", "software engineering",
        "data science", "artificial intelligence", "mobile development",
        "cloud computing", "cybersecurity", "database", "devops"
    ]

    # Default location
    DEFAULT_LOCATION: str = os.getenv('DEFAULT_LOCATION', 'Remote')

    # Platform settings
    PLATFORMS: list = ['LinkedIn', 'Internshala', 'AngelList', 'Indeed']

    # Logging configuration
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE: str = os.getenv('LOG_FILE', 'internship_bot.log')

    @classmethod
    def validate_required_keys(cls) -> None:
        """Validate that all required API keys are present."""
        required_keys = [
            'OPENAI_API_KEY', 'GEMINI_API_KEY', 'GROQ_API_KEY',
            'COHERE_API_KEY', 'OPENROUTER_API_KEY',
            'LINKEDIN_EMAIL', 'LINKEDIN_PASSWORD',
            'INTERNSHALA_EMAIL', 'INTERNSHALA_PASSWORD',
            'INDEED_EMAIL', 'INDEED_PASSWORD'
        ]
        
        missing = [key for key in required_keys if not getattr(cls, key, None)]
        if missing:
            raise ValueError(f"Missing required configuration values: {', '.join(missing)}")

    @classmethod
    def to_dict(cls) -> Dict[str, Any]:
        """Convert configuration to dictionary, excluding sensitive data."""
        sensitive = {'PASSWORD', 'KEY', 'SECRET', 'TOKEN'}
        return {
            k: v for k, v in cls.__dict__.items()
            if not k.startswith('_') and 
               not any(s in k for s in sensitive) and
               not callable(getattr(cls, k))
        }

# Initialize configuration
config = Config()

# Set environment variables for the bot
os.environ['OPENAI_API_KEY'] = config.OPENAI_API_KEY
os.environ['GEMINI_API_KEY'] = config.GEMINI_API_KEY
os.environ['GROQ_API_KEY'] = config.GROQ_API_KEY
os.environ['COHERE_API_KEY'] = config.COHERE_API_KEY
os.environ['OPENROUTER_API_KEY'] = config.OPENROUTER_API_KEY

def get_config() -> Dict[str, Any]:
    """Get the complete configuration as a dictionary."""
    return config.to_dict()

def update_config(new_config: Dict[str, Any]) -> None:
    """Update configuration with new values."""
    for key, value in new_config.items():
        if hasattr(Config, key):
            setattr(Config, key, value)
            # Update environment variables for API keys
            if key in os.environ:
                os.environ[key] = str(value)

# Validate required configuration on import
config.validate_required_keys()