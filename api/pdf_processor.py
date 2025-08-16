"""
PDF processing module using PyMuPDF
Handles PDF file parsing and page extraction functionality
"""

import fitz  # PyMuPDF
from typing import List, Dict, Any
from .utils import Logger

logger = Logger.get_logger("pdf_processor")


class PDFProcessor:
    """PDF processing class for extracting pages and text content"""
    
    @staticmethod
    def extract_pages_from_pdf(pdf_data: bytes, source_filename: str = None) -> List[Dict[str, Any]]:
        """
        Extract pages from PDF binary data using PyMuPDF
        
        Args:
            pdf_data (bytes): Binary PDF file data
            source_filename (str, optional): Original filename to include in metadata
            
        Returns:
            List[Dict[str, Any]]: List of pages with page_number, content, char_count, and optional source_filename
            
        Raises:
            Exception: If PDF is corrupted or cannot be processed
        """
        try:
            logger.info("Starting PDF processing")
            
            # Open PDF from binary data
            pdf_document = fitz.open(stream=pdf_data, filetype="pdf")
            pages = []
            
            logger.info(f"PDF opened successfully. Total pages: {pdf_document.page_count}")
            
            # Extract text from each page
            for page_num in range(pdf_document.page_count):
                page = pdf_document[page_num]
                text_content = page.get_text()
                
                # Clean up text content
                cleaned_content = PDFProcessor._clean_text_content(text_content)
                char_count = len(cleaned_content)
                
                page_data = {
                    "page_number": page_num + 1,  # 1-indexed for user-friendly display
                    "content": cleaned_content,
                    "char_count": char_count
                }
                
                # Add source filename if provided
                if source_filename:
                    page_data["source_filename"] = source_filename
                
                pages.append(page_data)
                logger.debug(f"Processed page {page_num + 1}: {char_count} characters")
            
            # Close the PDF document
            pdf_document.close()
            
            logger.info(f"PDF processing completed. Extracted {len(pages)} pages")
            return pages
            
        except fitz.fitz.FileDataError as e:
            logger.error(f"Invalid PDF file format: {str(e)}")
            raise Exception("Invalid or corrupted PDF file")
        except fitz.fitz.EmptyFileError as e:
            logger.error(f"Empty PDF file: {str(e)}")
            raise Exception("PDF file is empty")
        except Exception as e:
            logger.error(f"Unexpected error during PDF processing: {str(e)}")
            raise Exception(f"Failed to process PDF file: {str(e)}")
    
    @staticmethod
    def _clean_text_content(text: str) -> str:
        """
        Clean and normalize extracted text content
        
        Args:
            text (str): Raw text extracted from PDF
            
        Returns:
            str: Cleaned text content
        """
        if not text:
            return ""
        
        # Remove excessive whitespace and normalize line breaks
        cleaned = text.strip()
        
        # Replace multiple consecutive whitespace characters with single space
        import re
        cleaned = re.sub(r'\s+', ' ', cleaned)
        
        # Remove control characters except newlines and tabs
        cleaned = ''.join(char for char in cleaned if ord(char) >= 32 or char in '\n\t')
        
        return cleaned
    
    @staticmethod
    def validate_pdf_format(pdf_data: bytes) -> bool:
        """
        Validate if the provided binary data is a valid PDF
        
        Args:
            pdf_data (bytes): Binary data to validate
            
        Returns:
            bool: True if valid PDF format, False otherwise
        """
        try:
            # Try to open the PDF to validate format
            pdf_document = fitz.open(stream=pdf_data, filetype="pdf")
            is_valid = pdf_document.page_count > 0
            pdf_document.close()
            return is_valid
        except Exception:
            return False