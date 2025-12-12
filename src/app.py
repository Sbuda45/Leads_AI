"""
Main application module for SmartLead.
Orchestrates all components to process leads end-to-end.
"""
import logging
import json
from pathlib import Path
from typing import Dict, List, Optional, Any

from .database import LeadDatabase
from .extractor import LeadExtractor
from .summarizer import LeadSummarizer
from .sentiment import SentimentAnalyzer
from .classifier import LeadClassifier

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SmartLeadApp:
    """Main application class that orchestrates lead processing."""
    
    def __init__(
        self,
        db_path: str = "data/leads.db",
        model_type: str = "transformers",
        model_name: Optional[str] = None
    ):
        """
        Initialize the SmartLead application.
        
        Args:
            db_path: Path to SQLite database
            model_type: Type of LLM backend ("transformers" or "ollama")
            model_name: Name of the model to use
        """
        logger.info("Initializing SmartLead application...")
        
        # Initialize components
        self.database = LeadDatabase(db_path)
        self.extractor = LeadExtractor()
        self.summarizer = LeadSummarizer(model_type=model_type, model_name=model_name)
        self.sentiment_analyzer = SentimentAnalyzer()
        self.classifier = LeadClassifier()
        
        logger.info("SmartLead application initialized")
    
    def process_lead(self, raw_text: str) -> Dict[str, Any]:
        """
        Process a single lead through the entire pipeline.
        
        Args:
            raw_text: Raw lead text/email
            
        Returns:
            Dictionary containing all processed lead information
        """
        logger.info("Processing new lead...")
        
        # Step 1: Extract structured information
        logger.debug("Extracting lead information...")
        extracted = self.extractor.extract_all(raw_text)
        
        # Step 2: Summarize
        logger.debug("Summarizing lead message...")
        summary = self.summarizer.summarize(raw_text)
        
        # Step 3: Analyze sentiment
        logger.debug("Analyzing sentiment...")
        sentiment_result = self.sentiment_analyzer.analyze(raw_text)
        
        # Step 4: Classify
        logger.debug("Classifying lead...")
        classification_result = self.classifier.classify(raw_text)
        
        # Compile results
        lead_data = {
            'raw_text': raw_text,
            'name': extracted['name'],
            'email': extracted['email'],
            'company': extracted['company'],
            'summary': summary,
            'sentiment': sentiment_result['sentiment'],
            'category': classification_result['category'],
            'metadata': {
                'sentiment_confidence': sentiment_result.get('confidence', 0.5),
                'category_confidence': classification_result.get('confidence', 0.5)
            }
        }
        
        # Step 5: Save to database
        logger.debug("Saving to database...")
        lead_id = self.database.insert_lead(lead_data)
        lead_data['id'] = lead_id
        
        logger.info(f"Lead processed successfully (ID: {lead_id})")
        return lead_data
    
    def process_leads_from_file(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Process multiple leads from a JSON file.
        
        Args:
            file_path: Path to JSON file containing leads
            
        Returns:
            List of processed lead dictionaries
        """
        logger.info(f"Processing leads from file: {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            leads_data = json.load(f)
        
        processed_leads = []
        
        # Handle different JSON structures
        if isinstance(leads_data, list):
            leads = leads_data
        elif isinstance(leads_data, dict) and 'leads' in leads_data:
            leads = leads_data['leads']
        else:
            logger.error("Invalid JSON structure. Expected list or dict with 'leads' key.")
            return []
        
        for i, lead in enumerate(leads):
            logger.info(f"Processing lead {i+1}/{len(leads)}")
            
            # Extract text from different possible structures
            if isinstance(lead, str):
                raw_text = lead
            elif isinstance(lead, dict):
                raw_text = lead.get('text', lead.get('message', lead.get('body', '')))
            else:
                logger.warning(f"Skipping invalid lead format: {lead}")
                continue
            
            if not raw_text:
                logger.warning(f"Skipping empty lead at index {i}")
                continue
            
            try:
                processed_lead = self.process_lead(raw_text)
                processed_leads.append(processed_lead)
            except Exception as e:
                logger.error(f"Error processing lead {i+1}: {e}")
                continue
        
        logger.info(f"Processed {len(processed_leads)} leads successfully")
        return processed_leads
    
    def get_all_leads(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Retrieve all processed leads.
        
        Args:
            limit: Optional limit on number of results
            
        Returns:
            List of lead dictionaries
        """
        return self.database.get_all_leads(limit=limit)
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get application statistics.
        
        Returns:
            Dictionary containing statistics
        """
        return self.database.get_statistics()
    
    def close(self):
        """Close database connections and cleanup."""
        self.database.close()


def main():
    """Main entry point for command-line usage."""
    import argparse
    
    parser = argparse.ArgumentParser(description='SmartLead: AI-Powered Lead Summarizer')
    parser.add_argument(
        '--input',
        type=str,
        help='Path to JSON file containing leads to process'
    )
    parser.add_argument(
        '--db',
        type=str,
        default='data/leads.db',
        help='Path to SQLite database file'
    )
    parser.add_argument(
        '--model-type',
        type=str,
        choices=['transformers', 'ollama'],
        default='transformers',
        help='Type of LLM backend to use'
    )
    parser.add_argument(
        '--model-name',
        type=str,
        default=None,
        help='Name of the model to use'
    )
    
    args = parser.parse_args()
    
    # Initialize app
    app = SmartLeadApp(
        db_path=args.db,
        model_type=args.model_type,
        model_name=args.model_name
    )
    
    try:
        if args.input:
            # Process leads from file
            app.process_leads_from_file(args.input)
        else:
            # Interactive mode
            print("SmartLead - AI-Powered Lead Summarizer")
            print("=" * 50)
            print("\nEnter lead text (or 'quit' to exit):\n")
            
            while True:
                lines = []
                print("> ", end='', flush=True)
                
                while True:
                    try:
                        line = input()
                        if line.strip().lower() == 'quit':
                            return
                        if line.strip() == '':
                            break
                        lines.append(line)
                    except EOFError:
                        return
                
                if lines:
                    raw_text = '\n'.join(lines)
                    result = app.process_lead(raw_text)
                    
                    print("\n" + "=" * 50)
                    print("PROCESSED LEAD:")
                    print("=" * 50)
                    print(f"ID: {result['id']}")
                    print(f"Name: {result.get('name', 'N/A')}")
                    print(f"Email: {result.get('email', 'N/A')}")
                    print(f"Company: {result.get('company', 'N/A')}")
                    print(f"Category: {result.get('category', 'N/A')}")
                    print(f"Sentiment: {result.get('sentiment', 'N/A')}")
                    print(f"\nSummary:\n{result.get('summary', 'N/A')}")
                    print("=" * 50 + "\n")
    finally:
        app.close()


if __name__ == '__main__':
    import sys
    import os
    # Add parent directory to path for direct execution
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    main()

