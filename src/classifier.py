"""
Lead classification module for SmartLead.
Classifies leads into categories: sales, support, partnership, pricing.
"""
import logging
from typing import Dict, Optional
import re

logger = logging.getLogger(__name__)


class LeadClassifier:
    """Classifies leads into predefined categories."""
    
    # Category keywords and patterns
    CATEGORY_PATTERNS = {
        'sales': [
            r'\b(buy|purchase|order|quote|pricing|price|cost|discount|deal)',
            r'\b(interested in|want to|looking to|considering)',
            r'\b(demo|trial|free trial|evaluation)',
            r'\b(how much|what.*cost|pricing|subscription)',
        ],
        'support': [
            r'\b(help|support|issue|problem|error|bug|broken|not working)',
            r'\b(fix|repair|resolve|troubleshoot|assistance)',
            r'\b(question|how to|how do|can.*help)',
            r'\b(complaint|concern|difficulty)',
        ],
        'partnership': [
            r'\b(partnership|partner|collaborate|collaboration|joint)',
            r'\b(integrate|integration|api|sdk)',
            r'\b(reseller|distributor|affiliate)',
            r'\b(white label|whitelabel|custom solution)',
        ],
        'pricing': [
            r'\b(pricing|price|cost|pricing plan|subscription|billing)',
            r'\b(how much|what.*cost|discount|budget)',
            r'\b(enterprise|enterprise pricing|volume discount)',
            r'\b(quote|quotation|estimate)',
        ],
    }
    
    def __init__(self):
        """Initialize the classifier."""
        self.compiled_patterns = {
            category: [re.compile(pattern, re.IGNORECASE) for pattern in patterns]
            for category, patterns in self.CATEGORY_PATTERNS.items()
        }
    
    def classify(self, text: str) -> Dict[str, any]:
        """
        Classify the lead into a category.
        
        Args:
            text: Text to classify
            
        Returns:
            Dictionary with category and confidence
        """
        if not text or not text.strip():
            return {
                'category': 'sales',  # Default category
                'confidence': 0.5
            }
        
        text_lower = text.lower()
        scores = {}
        
        # Score each category
        for category, patterns in self.compiled_patterns.items():
            score = 0
            matches = 0
            
            for pattern in patterns:
                if pattern.search(text):
                    matches += 1
                    score += 1
            
            # Normalize score
            if matches > 0:
                scores[category] = min(matches / len(patterns), 1.0)
            else:
                scores[category] = 0.0
        
        # Determine best category
        if not scores or max(scores.values()) == 0:
            # Default to sales if no matches
            category = 'sales'
            confidence = 0.3
        else:
            category = max(scores, key=scores.get)
            confidence = scores[category]
        
        # Special handling: if pricing is detected, it might be a pricing inquiry
        # but could also be sales. Prioritize pricing if it's specifically about pricing.
        if scores.get('pricing', 0) > 0.5 and scores.get('sales', 0) < 0.5:
            category = 'pricing'
            confidence = scores['pricing']
        
        logger.debug(f"Classified as: {category} (confidence: {confidence:.2f})")
        return {
            'category': category,
            'confidence': confidence
        }
    
    def get_category(self, text: str) -> str:
        """
        Get just the category label.
        
        Args:
            text: Text to classify
            
        Returns:
            Category label
        """
        result = self.classify(text)
        return result['category']


