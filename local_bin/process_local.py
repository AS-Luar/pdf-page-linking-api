#!/usr/bin/env python3
"""
Local PDF processing script for PDF Page Linking API
Processes PDF files locally using the same logic as the production API
"""

import sys
import json
from pathlib import Path
from typing import List, Dict, Any

# Add parent directory to path to import api modules
sys.path.append(str(Path(__file__).parent.parent))

from api.pdf_processor import PDFProcessor
from api.utils import Logger, ErrorHandler


def find_pdf_files(directory: Path) -> List[Path]:
    """Find all PDF files in the given directory"""
    return list(directory.glob("*.pdf"))


def add_filename_metadata(pages_data: List[Dict[str, Any]], filename: str) -> List[Dict[str, Any]]:
    """Add filename metadata to each page object"""
    enhanced_pages = []
    for page in pages_data:
        enhanced_page = page.copy()
        enhanced_page["source_filename"] = filename
        enhanced_pages.append(enhanced_page)
    return enhanced_pages


def process_local_pdf():
    """Process PDF files from local_bin/ and save to local_bin/{filename}.json"""
    logger = Logger.get_logger("local_processor")
    
    local_bin_dir = Path(__file__).parent
    
    print("🔍 PDF Page Linking API - Local Processor")
    print("=" * 45)
    
    # Find all PDF files in local_bin directory
    pdf_files = find_pdf_files(local_bin_dir)
    
    if not pdf_files:
        error_msg = f"No PDF files found in {local_bin_dir}"
        print(f"❌ Error: {error_msg}")
        print(f"💡 Usage: Place your PDF file(s) in the local_bin folder")
        
        # Save error response to output file
        error_response = ErrorHandler.format_error_response(
            message=error_msg,
            error_code="FILE_NOT_FOUND"
        )
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(error_response, f, indent=2)
        
        return
    
    # If multiple PDFs found, process the first one (or could prompt user)
    if len(pdf_files) > 1:
        print(f"📁 Found {len(pdf_files)} PDF files:")
        for i, pdf_file in enumerate(pdf_files, 1):
            print(f"   {i}. {pdf_file.name}")
        print(f"📝 Processing the first file: {pdf_files[0].name}")
        print()
    
    input_path = pdf_files[0]
    filename = input_path.name
    
    # Create output filename matching PDF name but with .json extension
    output_filename = input_path.stem + ".json"
    output_path = local_bin_dir / output_filename
    
    try:
        print(f"📖 Reading PDF file: {filename}")
        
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
        
        # Add filename metadata to each page
        enhanced_pages = add_filename_metadata(pages_data, filename)
        total_pages = len(enhanced_pages)
        
        # Create enhanced response format with source filename
        response_data = {
            "source_filename": filename,
            "pages": enhanced_pages,
            "total_pages": total_pages
        }
        
        response = ErrorHandler.format_success_response(
            message=f"PDF '{filename}' successfully split into {total_pages} pages",
            data=response_data
        )
        
        # Save result to output file
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(response, f, indent=2, ensure_ascii=False)
        
        # Display success information
        print("✅ Processing completed successfully!")
        print(f"📄 Source file: {filename}")
        print(f"📄 Total pages extracted: {total_pages}")
        print(f"💾 Results saved to: {output_path.name}")
        print(f"📝 Output file: {output_filename}")
        print()
        print("📊 Page Summary:")
        print("-" * 50)
        
        for page in enhanced_pages:
            page_num = page["page_number"]
            char_count = page["char_count"]
            preview = page["content"][:40].replace('\n', ' ') if page["content"] else "(empty)"
            print(f"  Page {page_num:2d}: {char_count:4d} chars - {preview}...")
        
        logger.info(f"Successfully processed {filename} with {total_pages} pages")
        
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