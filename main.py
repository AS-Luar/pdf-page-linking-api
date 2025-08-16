"""
FastAPI application for PDF Page Linking API
Main application entry point with route definitions
"""

from fastapi import FastAPI, UploadFile, File, HTTPException, status
from fastapi.responses import JSONResponse
from typing import Dict, Any
import uvicorn

from api.config import config
from api.utils import Logger, ErrorHandler
from api.pdf_processor import PDFProcessor

# Initialize logger
logger = Logger.get_logger("main")

# Create FastAPI application
app = FastAPI(
    title=config.API_TITLE,
    description=config.API_DESCRIPTION,
    version=config.API_VERSION,
    debug=config.is_debug()
)


@app.get("/health")
async def health_check() -> Dict[str, Any]:
    """
    Health check endpoint to verify API status
    
    Returns:
        Dict[str, Any]: Health status information
    """
    logger.info("Health check requested")
    return ErrorHandler.format_success_response(
        message="API is running successfully",
        data={
            "status": "healthy",
            "version": config.API_VERSION
        }
    )


@app.post("/split-pdf")
async def split_pdf(file: UploadFile = File(...)) -> JSONResponse:
    """
    Split PDF file into individual pages with text extraction
    
    Args:
        file (UploadFile): PDF file uploaded via multipart/form-data
        
    Returns:
        JSONResponse: JSON response with pages array and total_pages count
        
    Raises:
        HTTPException: For various error conditions (invalid file, size limits, etc.)
    """
    logger.info(f"PDF split request received. Filename: {file.filename}")
    
    try:
        # Validate content type
        if file.content_type not in config.ALLOWED_CONTENT_TYPES:
            logger.warning(f"Invalid content type: {file.content_type}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=ErrorHandler.format_error_response(
                    message="Invalid file type. Only PDF files are allowed.",
                    error_code="INVALID_FILE_TYPE"
                )
            )
        
        # Read file data
        pdf_data = await file.read()
        file_size = len(pdf_data)
        
        logger.info(f"File read successfully. Size: {file_size} bytes")
        
        # Validate file size
        if not config.validate_file_size(file_size):
            logger.warning(f"File size exceeds limit: {file_size} bytes")
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=ErrorHandler.format_error_response(
                    message=f"File size ({file_size} bytes) exceeds maximum allowed size ({config.MAX_FILE_SIZE} bytes)",
                    error_code="FILE_TOO_LARGE"
                )
            )
        
        # Validate PDF format
        if not PDFProcessor.validate_pdf_format(pdf_data):
            logger.warning("Invalid PDF format detected")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=ErrorHandler.format_error_response(
                    message="Invalid PDF file format",
                    error_code="INVALID_PDF_FORMAT"
                )
            )
        
        # Process PDF and extract pages
        try:
            pages = PDFProcessor.extract_pages_from_pdf(pdf_data, file.filename)
            total_pages = len(pages)
            
            logger.info(f"PDF processing completed successfully. Total pages: {total_pages}")
            
            # Format successful response
            response_data = {
                "source_filename": file.filename,
                "pages": pages,
                "total_pages": total_pages
            }
            
            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content=ErrorHandler.format_success_response(
                    message=f"PDF '{file.filename}' successfully split into {total_pages} pages",
                    data=response_data
                )
            )
            
        except Exception as processing_error:
            logger.error(f"PDF processing failed: {str(processing_error)}")
            raise ErrorHandler.handle_file_error(processing_error, logger)
    
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        # Handle unexpected errors
        logger.error(f"Unexpected error in split_pdf endpoint: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorHandler.format_error_response(
                message="Internal server error occurred",
                error_code="INTERNAL_ERROR"
            )
        )


@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Handle 404 errors with standardized response format"""
    return JSONResponse(
        status_code=404,
        content=ErrorHandler.format_error_response(
            message="Endpoint not found",
            error_code="NOT_FOUND"
        )
    )


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """Handle 500 errors with standardized response format"""
    logger.error(f"Internal server error: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content=ErrorHandler.format_error_response(
            message="Internal server error",
            error_code="INTERNAL_ERROR"
        )
    )


if __name__ == "__main__":
    port = config.get_port()
    logger.info(f"Starting PDF Page Linking API on port {port}")
    logger.info(f"Debug mode: {config.is_debug()}")
    logger.info(f"Max file size: {config.MAX_FILE_SIZE} bytes")
    
    uvicorn.run(
        "main:app",
        host=config.HOST,
        port=port,
        reload=config.is_debug(),
        log_level=config.LOG_LEVEL.lower()
    )