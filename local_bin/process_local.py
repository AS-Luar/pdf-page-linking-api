#!/usr/bin/env python3
"""
Local PDF processing script for PDF Page Linking API
Processes PDF files locally using the same logic as the production API
"""

import sys
import json
from pathlib import Path

# Add parent directory to path to import api modules
sys.path.append(str(Path(__file__).parent.parent))

from api.pdf_processor import PDFProcessor
from api.utils import Logger, ErrorHandler


def process_local_pdf():
    """Process PDF from local_bin/input.pdf and save to local_bin/output.json"""
    logger = Logger.get_logger("local_processor")
    
    input_path = Path(__file__).parent / "input.pdf"
    output_path = Path(__file__).parent / "output.json"
    
    print("🔍 PDF Page Linking API - Local Processor")
    print("=" * 45)
    
    if not input_path.exists():
        error_msg = f"No input.pdf found in {input_path.parent}"
        print(f"❌ Error: {error_msg}")
        print(f"💡 Usage: Place your PDF file as '{input_path.name}' in the local_bin folder")
        
        # Save error response to output file
        error_response = ErrorHandler.format_error_response(
            message=error_msg,
            error_code="FILE_NOT_FOUND"
        )
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(error_response, f, indent=2)
        
        return
    
    try:
        print(f"📖 Reading PDF file: {input_path.name}")
        
        # Read PDF file
        with open(input_path, 'rb') as f:
            pdf_data = f.read()
        
        file_size = len(pdf_data)
        print(f"📏 File size: {file_size:,} bytes")
        
        # Validate PDF format using same logic as API
        if not PDFProcessor.validate_pdf_format(pdf_data):
            raise Exception("Invalid or corrupted PDF file")
        
        print("⚙️  Processing PDF pages...")
        
        # Process using same function as API
        pages_data = PDFProcessor.extract_pages_from_pdf(pdf_data)
        total_pages = len(pages_data)
        
        # Create same response format as API endpoint
        response_data = {
            "pages": pages_data,
            "total_pages": total_pages
        }
        
        response = ErrorHandler.format_success_response(
            message=f"PDF successfully split into {total_pages} pages",
            data=response_data
        )
        
        # Save result to output file
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(response, f, indent=2, ensure_ascii=False)
        
        # Display success information
        print("✅ Processing completed successfully!")
        print(f"📄 Total pages extracted: {total_pages}")
        print(f"💾 Results saved to: {output_path.name}")
        print()
        print("📊 Page Summary:")
        print("-" * 30)
        
        for page in pages_data:
            page_num = page["page_number"]
            char_count = page["char_count"]
            preview = page["content"][:50].replace('\n', ' ') if page["content"] else "(empty)"
            print(f"  Page {page_num:2d}: {char_count:4d} chars - {preview}...")
        
        logger.info(f"Successfully processed {input_path.name} with {total_pages} pages")
        
    except Exception as e:
        error_msg = str(e)
        print(f"❌ Error processing PDF: {error_msg}")
        
        # Create error response using same format as API
        error_response = ErrorHandler.format_error_response(
            message=error_msg,
            error_code="PROCESSING_ERROR"
        )
        
        # Save error to output file
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(error_response, f, indent=2)
        
        logger.error(f"PDF processing failed: {error_msg}")
        
        # Provide helpful error context
        if "corrupted" in error_msg.lower() or "invalid" in error_msg.lower():
            print("💡 Tip: Ensure the PDF file is not corrupted and is a valid PDF format")
        elif "empty" in error_msg.lower():
            print("💡 Tip: The PDF file appears to be empty or has no content")
        else:
            print("💡 Tip: Check that the file is a valid PDF and try again")


if __name__ == "__main__":
    process_local_pdf()