"""
Utility module for PDF Page Linking API
Provides centralized logging and error handling functionality
"""

import logging
import sys
from typing import Dict, Any, Optional
from fastapi import HTTPException
from .config import config


class Logger:
    """Centralized logger system with component-based naming"""
    
    _loggers: Dict[str, logging.Logger] = {}
    
    @classmethod
    def get_logger(cls, component_name: str) -> logging.Logger:
        """Get or create a logger for a specific component"""
        if component_name not in cls._loggers:
            logger = logging.getLogger(component_name)
            
            if not logger.handlers:
                handler = logging.StreamHandler(sys.stdout)
                formatter = logging.Formatter(config.LOG_FORMAT)
                handler.setFormatter(formatter)
                logger.addHandler(handler)
                logger.setLevel(getattr(logging, config.LOG_LEVEL))
            
            cls._loggers[component_name] = logger
        
        return cls._loggers[component_name]


class ErrorHandler:
    """Standardized error response formatting and handling"""
    
    @staticmethod
    def format_error_response(
        success: bool = False,
        message: str = "",
        error_code: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Format standardized error response"""
        response = {
            "success": success,
            "message": message
        }
        
        if error_code:
            response["error_code"] = error_code
        
        if details:
            response["details"] = details
        
        return response
    
    @staticmethod
    def format_success_response(
        message: str = "Operation completed successfully",
        data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Format standardized success response"""
        response = {
            "success": True,
            "message": message
        }
        
        if data:
            response.update(data)
        
        return response
    
    @staticmethod
    def handle_file_error(error: Exception, logger: logging.Logger) -> HTTPException:
        """Handle file processing errors with appropriate HTTP status codes"""
        error_msg = str(error)
        logger.error(f"File processing error: {error_msg}")
        
        if "corrupted" in error_msg.lower() or "invalid" in error_msg.lower():
            return HTTPException(
                status_code=400,
                detail=ErrorHandler.format_error_response(
                    message="Invalid or corrupted PDF file",
                    error_code="INVALID_PDF"
                )
            )
        elif "size" in error_msg.lower():
            return HTTPException(
                status_code=413,
                detail=ErrorHandler.format_error_response(
                    message="File size exceeds maximum allowed limit",
                    error_code="FILE_TOO_LARGE"
                )
            )
        else:
            return HTTPException(
                status_code=500,
                detail=ErrorHandler.format_error_response(
                    message="Internal server error during file processing",
                    error_code="PROCESSING_ERROR"
                )
            )