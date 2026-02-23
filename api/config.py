"""
Configuration module for PDF Page Linking API
Centralizes all environment variables and application settings
"""

import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration class with environment variable handling"""
    
    # Server Configuration
    PORT: int = int(os.getenv("PORT", "3011"))
    FALLBACK_PORT: int = int(os.getenv("FALLBACK_PORT", "3000"))
    HOST: str = os.getenv("HOST", "0.0.0.0")
    
    # Application Settings
    MAX_FILE_SIZE: int = int(os.getenv("MAX_FILE_SIZE", "50")) * 1024 * 1024  # 50MB default
    DEBUG_MODE: bool = os.getenv("DEBUG_MODE", "False").lower() == "true"
    
    # Logging Configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO").upper()
    LOG_FORMAT: str = os.getenv("LOG_FORMAT", "%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    
    # API Configuration
    API_TITLE: str = "PDF Page Linking API"
    API_DESCRIPTION: str = "API for splitting PDF files into individual pages with text extraction"
    API_VERSION: str = "1.0.0"
    
    # File Processing Settings
    ALLOWED_CONTENT_TYPES: list = ["application/pdf"]
    DEFAULT_ENCODING: str = "utf-8"
    
    @classmethod
    def get_port(cls) -> int:
        """Get the port to use, with fallback logic"""
        return cls.PORT if cls.PORT != 0 else cls.FALLBACK_PORT
    
    @classmethod
    def is_debug(cls) -> bool:
        """Check if debug mode is enabled"""
        return cls.DEBUG_MODE
    
    @classmethod
    def validate_file_size(cls, file_size: int) -> bool:
        """Validate if file size is within allowed limits"""
        return file_size <= cls.MAX_FILE_SIZE


# Create singleton instance
config = Config()