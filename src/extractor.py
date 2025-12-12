"""
Lead extraction module for SmartLead.
Extracts name, email, and company from raw text using regex and NLP.
"""
import re
import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class LeadExtractor:
    """Extracts structured information from raw lead text."""
    
    # Email regex pattern
    EMAIL_PATTERN = re.compile(
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    )
    
    # Common company indicators
    COMPANY_INDICATORS = [
        r'\b(?:at|from|with|works? at|employed by|company:|organization:)\s+([A-Z][A-Za-z0-9\s&.,-]+)',
        r'\b([A-Z][A-Za-z0-9\s&.,-]+)\s+(?:Inc\.?|LLC|Ltd\.?|Corp\.?|Corporation)',
        r'company[:\s]+([A-Z][A-Za-z0-9\s&.,-]+)',
    ]
    
    # Name patterns (common first/last name indicators)
    NAME_PATTERNS = [
        r'\b(?:Hi|Hello|Dear|From|Name[:\s]+|I\'m|I am|This is)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)',
        r'^([A-Z][a-z]+\s+[A-Z][a-z]+)',  # Start of line
        r'([A-Z][a-z]+\s+[A-Z][a-z]+)\s+<',  # Before email
    ]
    
    def __init__(self):
        """Initialize the lead extractor."""
        self.company_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in self.COMPANY_INDICATORS]
        self.name_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in self.NAME_PATTERNS]
    
    def extract_email(self, text: str) -> Optional[str]:
        """
        Extract email address from text.
        
        Args:
            text: Raw text to search
            
        Returns:
            Email address if found, None otherwise
        """
        matches = self.EMAIL_PATTERN.findall(text)
        if matches:
            # Return the first valid email
            email = matches[0].lower().strip()
            logger.debug(f"Extracted email: {email}")
            return email
        return None
    
    def extract_name(self, text: str) -> Optional[str]:
        """
        Extract person's name from text.
        
        Args:
            text: Raw text to search
            
        Returns:
            Name if found, None otherwise
        """
        # Try each pattern
        for pattern in self.name_patterns:
            match = pattern.search(text)
            if match:
                name = match.group(1).strip()
                # Basic validation: should be 2-4 words, start with capital
                words = name.split()
                if 2 <= len(words) <= 4 and all(word[0].isupper() for word in words if word):
                    logger.debug(f"Extracted name: {name}")
                    return name
        
        # Fallback: look for common name patterns in signature blocks
        lines = text.split('\n')
        for line in lines[:5]:  # Check first 5 lines
            line = line.strip()
            # Look for "Name: John Doe" or similar
            if ':' in line:
                parts = line.split(':', 1)
                if len(parts) == 2:
                    potential_name = parts[1].strip()
                    words = potential_name.split()
                    if 2 <= len(words) <= 4:
                        return potential_name
        
        return None
    
    def extract_company(self, text: str) -> Optional[str]:
        """
        Extract company name from text.
        
        Args:
            text: Raw text to search
            
        Returns:
            Company name if found, None otherwise
        """
        # Try each company pattern
        for pattern in self.company_patterns:
            match = pattern.search(text)
            if match:
                company = match.group(1).strip()
                # Clean up common suffixes/prefixes
                company = re.sub(r'\s+(Inc\.?|LLC|Ltd\.?|Corp\.?|Corporation)$', '', company, flags=re.IGNORECASE)
                if len(company) > 2:  # Basic validation
                    logger.debug(f"Extracted company: {company}")
                    return company
        
        # Fallback: look for company in signature or structured format
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if any(keyword in line.lower() for keyword in ['company:', 'organization:', 'firm:']):
                if ':' in line:
                    parts = line.split(':', 1)
                    if len(parts) == 2:
                        company = parts[1].strip()
                        if len(company) > 2:
                            return company
        
        return None
    
    def extract_all(self, text: str) -> Dict[str, Optional[str]]:
        """
        Extract all lead information from text.
        
        Args:
            text: Raw text containing lead information
            
        Returns:
            Dictionary with extracted information
        """
        if not text or not text.strip():
            return {
                'name': None,
                'email': None,
                'company': None
            }
        
        result = {
            'name': self.extract_name(text),
            'email': self.extract_email(text),
            'company': self.extract_company(text)
        }
        
        logger.info(f"Extracted lead info: {result}")
        return result


