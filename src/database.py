"""
Database module for SmartLead.
Handles SQLite database operations for storing lead summaries.
"""
import sqlite3
import logging
from datetime import datetime
from typing import Optional, List, Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)


class LeadDatabase:
    """Manages SQLite database operations for lead summaries."""
    
    def __init__(self, db_path: str = "data/leads.db"):
        """
        Initialize the database connection.
        
        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = db_path
        self._ensure_db_directory()
        self._init_database()
    
    def _ensure_db_directory(self):
        """Ensure the database directory exists."""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
    
    def _init_database(self):
        """Initialize the database schema."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                raw_text TEXT NOT NULL,
                name TEXT,
                email TEXT,
                company TEXT,
                summary TEXT,
                sentiment TEXT,
                category TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create index for faster queries
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_email ON leads(email)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_category ON leads(category)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_created_at ON leads(created_at)
        """)
        
        conn.commit()
        conn.close()
        logger.info(f"Database initialized at {self.db_path}")
    
    def insert_lead(self, lead_data: Dict[str, Any]) -> int:
        """
        Insert a new lead into the database.
        
        Args:
            lead_data: Dictionary containing lead information
            
        Returns:
            The ID of the inserted lead
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO leads (
                raw_text, name, email, company, summary, 
                sentiment, category
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            lead_data.get('raw_text', ''),
            lead_data.get('name'),
            lead_data.get('email'),
            lead_data.get('company'),
            lead_data.get('summary'),
            lead_data.get('sentiment'),
            lead_data.get('category')
        ))
        
        lead_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        logger.info(f"Lead inserted with ID: {lead_id}")
        return lead_id
    
    def get_lead(self, lead_id: int) -> Optional[Dict[str, Any]]:
        """
        Retrieve a lead by ID.
        
        Args:
            lead_id: The ID of the lead
            
        Returns:
            Dictionary containing lead data or None if not found
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM leads WHERE id = ?", (lead_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return dict(row)
        return None
    
    def get_all_leads(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Retrieve all leads from the database.
        
        Args:
            limit: Optional limit on number of results
            
        Returns:
            List of dictionaries containing lead data
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        query = "SELECT * FROM leads ORDER BY created_at DESC"
        if limit:
            query += f" LIMIT {limit}"
        
        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_leads_by_category(self, category: str) -> List[Dict[str, Any]]:
        """
        Retrieve leads filtered by category.
        
        Args:
            category: The category to filter by
            
        Returns:
            List of dictionaries containing lead data
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM leads WHERE category = ? ORDER BY created_at DESC", (category,))
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_leads_by_sentiment(self, sentiment: str) -> List[Dict[str, Any]]:
        """
        Retrieve leads filtered by sentiment.
        
        Args:
            sentiment: The sentiment to filter by
            
        Returns:
            List of dictionaries containing lead data
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM leads WHERE sentiment = ? ORDER BY created_at DESC", (sentiment,))
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get database statistics.
        
        Returns:
            Dictionary containing statistics
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total leads
        cursor.execute("SELECT COUNT(*) FROM leads")
        total_leads = cursor.fetchone()[0]
        
        # By category
        cursor.execute("""
            SELECT category, COUNT(*) as count 
            FROM leads 
            WHERE category IS NOT NULL
            GROUP BY category
        """)
        by_category = {row[0]: row[1] for row in cursor.fetchall()}
        
        # By sentiment
        cursor.execute("""
            SELECT sentiment, COUNT(*) as count 
            FROM leads 
            WHERE sentiment IS NOT NULL
            GROUP BY sentiment
        """)
        by_sentiment = {row[0]: row[1] for row in cursor.fetchall()}
        
        conn.close()
        
        return {
            'total_leads': total_leads,
            'by_category': by_category,
            'by_sentiment': by_sentiment
        }
    
    def close(self):
        """Close database connection (mainly for cleanup)."""
        # SQLite connections are closed automatically, but this method
        # provides a consistent interface
        pass


