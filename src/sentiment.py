"""
Sentiment analysis module for SmartLead.
Detects sentiment (positive, neutral, negative) using local models.
"""
import logging
from typing import Dict, Optional
import warnings

warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)


class SentimentAnalyzer:
    """Analyzes sentiment of lead messages."""
    
    def __init__(self, use_ml: bool = True):
        """
        Initialize the sentiment analyzer.
        
        Args:
            use_ml: Whether to use ML model (True) or rule-based (False)
        """
        self.use_ml = use_ml
        self.model = None
        self.tokenizer = None
        
        if use_ml:
            self._load_model()
        else:
            self._load_keywords()
    
    def _load_model(self):
        """Load sentiment analysis model."""
        try:
            from transformers import pipeline
            
            # Use a lightweight sentiment analysis model
            self.sentiment_pipeline = pipeline(
                "sentiment-analysis",
                model="cardiffnlp/twitter-roberta-base-sentiment-latest",
                device=-1  # CPU by default
            )
            logger.info("Loaded sentiment analysis model")
        except ImportError:
            logger.warning("transformers not available, using rule-based sentiment")
            self.use_ml = False
            self._load_keywords()
        except Exception as e:
            logger.warning(f"Could not load ML model: {e}, using rule-based")
            self.use_ml = False
            self._load_keywords()
    
    def _load_keywords(self):
        """Load keyword-based sentiment dictionaries."""
        self.positive_keywords = {
            'interested', 'excited', 'great', 'excellent', 'wonderful', 'amazing',
            'love', 'perfect', 'fantastic', 'awesome', 'thank', 'thanks',
            'appreciate', 'helpful', 'good', 'best', 'pleased', 'satisfied',
            'happy', 'glad', 'looking forward', 'eager', 'enthusiastic'
        }
        
        self.negative_keywords = {
            'disappointed', 'frustrated', 'angry', 'upset', 'terrible', 'awful',
            'horrible', 'bad', 'worst', 'hate', 'complaint', 'issue', 'problem',
            'error', 'broken', 'failed', 'unsatisfied', 'unhappy', 'concerned',
            'worried', 'urgent', 'critical', 'unacceptable'
        }
    
    def analyze(self, text: str) -> Dict[str, any]:
        """
        Analyze sentiment of the given text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with sentiment label and confidence
        """
        if not text or not text.strip():
            return {
                'sentiment': 'neutral',
                'confidence': 0.5
            }
        
        if self.use_ml and hasattr(self, 'sentiment_pipeline') and self.sentiment_pipeline:
            return self._analyze_ml(text)
        else:
            return self._analyze_rule_based(text)
    
    def _analyze_ml(self, text: str) -> Dict[str, any]:
        """Analyze sentiment using ML model."""
        try:
            # Truncate if too long
            max_length = 512
            if len(text) > max_length:
                text = text[:max_length]
            
            result = self.sentiment_pipeline(text)[0]
            
            # Map model labels to our labels
            label = result['label'].lower()
            score = result['score']
            
            # Map common sentiment labels
            if 'positive' in label or 'pos' in label:
                sentiment = 'positive'
            elif 'negative' in label or 'neg' in label:
                sentiment = 'negative'
            else:
                sentiment = 'neutral'
            
            logger.debug(f"ML sentiment: {sentiment} (confidence: {score:.2f})")
            return {
                'sentiment': sentiment,
                'confidence': score
            }
        except Exception as e:
            logger.warning(f"ML sentiment analysis failed: {e}")
            return self._analyze_rule_based(text)
    
    def _analyze_rule_based(self, text: str) -> Dict[str, any]:
        """Analyze sentiment using rule-based keyword matching."""
        text_lower = text.lower()
        
        positive_count = sum(1 for keyword in self.positive_keywords if keyword in text_lower)
        negative_count = sum(1 for keyword in self.negative_keywords if keyword in text_lower)
        
        # Calculate scores
        total_words = len(text.split())
        positive_score = positive_count / max(total_words, 1)
        negative_score = negative_count / max(total_words, 1)
        
        # Determine sentiment
        if positive_score > negative_score and positive_count > 0:
            sentiment = 'positive'
            confidence = min(0.5 + positive_score, 0.9)
        elif negative_score > positive_score and negative_count > 0:
            sentiment = 'negative'
            confidence = min(0.5 + negative_score, 0.9)
        else:
            sentiment = 'neutral'
            confidence = 0.5
        
        logger.debug(f"Rule-based sentiment: {sentiment} (pos: {positive_count}, neg: {negative_count})")
        return {
            'sentiment': sentiment,
            'confidence': confidence
        }
    
    def get_sentiment_label(self, text: str) -> str:
        """
        Get just the sentiment label.
        
        Args:
            text: Text to analyze
            
        Returns:
            Sentiment label ('positive', 'neutral', or 'negative')
        """
        result = self.analyze(text)
        return result['sentiment']


