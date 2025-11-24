"""Knowledge base setup for Recruitment Chatbot"""
import os
import logging
import shutil
from pathlib import Path
from agno.knowledge import Knowledge
# from agno.knowledge.embedder.google import GeminiEmbedder
from agno.knowledge.embedder.openai import OpenAIEmbedder
from agno.vectordb.lancedb import LanceDb
from agno.knowledge.chunking.row import RowChunking
from agno.knowledge.reader.csv_reader import CSVReader
from google_sheets_loader import GoogleSheetsLoader

# Configure logging
logger = logging.getLogger(__name__)


def setup_knowledge_base(
    lancedb_path: str = "tmp/lancedb",
    table_name: str = "recruitment_knowledge",
    use_google_sheets: bool = True,
    clear_existing: bool = False,
) -> Knowledge:
    """
    Setup knowledge base with LanceDB and data from Google Sheets.
    
    Args:
        lancedb_path: Path to LanceDB storage
        table_name: Name of the LanceDB table
        use_google_sheets: Whether to load data from Google Sheets (default: True)
        clear_existing: If True, clear existing LanceDB table before loading new data (default: False)
    
    Returns:
        Knowledge: Configured knowledge base
    """
    # Create directories if they don't exist
    Path(lancedb_path).parent.mkdir(parents=True, exist_ok=True)
    os.makedirs("tmp", exist_ok=True)
    
    # Clear existing LanceDB table if requested
    if clear_existing:
        try:
            table_path = os.path.join(lancedb_path, f"{table_name}.lance")
            if os.path.exists(table_path):
                logger.info("🗑️ Clearing existing LanceDB table: %s", table_path)
                shutil.rmtree(table_path)
                logger.info("✅ Cleared existing LanceDB table")
        except Exception as e:
            logger.warning("⚠️ Could not clear existing LanceDB table: %s", e)
    
    # Initialize knowledge base with LanceDB
    knowledge = Knowledge(
        vector_db=LanceDb(
            uri=lancedb_path,
            table_name=table_name,
            embedder=OpenAIEmbedder(),
        ),
        max_results=3
    )
    
    # Load from Google Sheets directly
    if use_google_sheets:
        try:
            logger.info("📥 Loading knowledge data from Google Sheets...")
            sheets_loader = GoogleSheetsLoader()
            
            # Load data from Google Sheets
            df = sheets_loader.load_knowledge_data()
            
            if df is not None and not df.empty:
                # Save to temporary CSV file for loading into knowledge base
                temp_csv_path = os.path.join("tmp", "recruitment_knowledge_temp.csv")
                df.to_csv(temp_csv_path, index=False, encoding='utf-8')
                logger.info("✅ Loaded %d records from Google Sheets", len(df))
                
                # Add CSV content with row-based chunking
                try:
                    knowledge.add_content(
                        path=temp_csv_path,
                        reader=CSVReader(
                            chunking_strategy=RowChunking(),
                        ),
                    )
                    logger.info("✅ Successfully added knowledge to vector database")
                    
                    # Clean up temporary file
                    try:
                        os.remove(temp_csv_path)
                    except Exception as e:
                        logger.warning("⚠️ Could not remove temporary file: %s", e)
                        
                except Exception as e:
                    logger.error("❌ Error adding knowledge to vector database: %s", e)
                    raise
            else:
                logger.warning("⚠️ No data loaded from Google Sheets or DataFrame is empty")
        except Exception as e:
            logger.error("❌ Error loading from Google Sheets: %s", e, exc_info=True)
            raise
    else:
        logger.warning("⚠️ Google Sheets loading is disabled")
    
    return knowledge


def add_additional_knowledge(knowledge: Knowledge, urls: list = None, files: list = None):
    """
    Add additional knowledge from URLs or files.
    
    Args:
        knowledge: Knowledge base instance
        urls: List of URLs to add
        files: List of file paths to add
    """
    if urls:
        for url in urls:
            try:
                knowledge.add_content(url=url)
                print(f"✅ Added knowledge from {url}")
            except Exception as e:
                print(f"⚠️ Warning: Could not load URL {url}: {e}")
    
    if files:
        for file_path in files:
            if os.path.exists(file_path):
                try:
                    knowledge.add_content(path=file_path)
                    print(f"✅ Added knowledge from {file_path}")
                except Exception as e:
                    print(f"⚠️ Warning: Could not load file {file_path}: {e}")
            else:
                print(f"⚠️ Warning: File not found at {file_path}")

