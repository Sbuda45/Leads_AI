"""
Summarization module for SmartLead.
Uses local LLM models for summarization (supports transformers and Ollama).
"""
import logging
from typing import Optional
import warnings

warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)


class LeadSummarizer:
    """Summarizes lead messages using local LLM models."""
    
    def __init__(self, model_type: str = "transformers", model_name: Optional[str] = None):
        """
        Initialize the summarizer.
        
        Args:
            model_type: Type of model backend ("transformers" or "ollama")
            model_name: Name of the model to use
        """
        self.model_type = model_type
        self.model_name = model_name or self._get_default_model()
        self.model = None
        self.tokenizer = None
        self._load_model()
    
    def _get_default_model(self) -> str:
        """Get default model name based on model type."""
        if self.model_type == "ollama":
            return "llama2"  # Default Ollama model
        else:
            # Use a lightweight, fast model for local inference
            return "facebook/bart-large-cnn"  # Good balance of quality and speed
    
    def _load_model(self):
        """Load the model and tokenizer."""
        try:
            if self.model_type == "ollama":
                self._load_ollama_model()
            else:
                self._load_transformers_model()
            logger.info(f"Model loaded: {self.model_name}")
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            logger.warning("Falling back to simple extractive summarization")
            self.model = None
    
    def _load_transformers_model(self):
        """Load model using transformers library."""
        try:
            from transformers import pipeline
            
            # Use a summarization pipeline
            self.summarizer_pipeline = pipeline(
                "summarization",
                model=self.model_name,
                device=-1  # CPU by default
            )
            logger.info(f"Loaded transformers model: {self.model_name}")
        except ImportError:
            logger.error("transformers library not installed. Install with: pip install transformers torch")
            raise
        except Exception as e:
            logger.warning(f"Could not load {self.model_name}, using fallback: {e}")
            self.summarizer_pipeline = None
    
    def _load_ollama_model(self):
        """Load model using Ollama."""
        try:
            import ollama
            # Test connection
            ollama.list()
            logger.info("Ollama connection established")
        except ImportError:
            logger.error("ollama library not installed. Install with: pip install ollama")
            raise
        except Exception as e:
            logger.error(f"Could not connect to Ollama: {e}")
            raise
    
    def summarize(self, text: str, max_length: int = 150, min_length: int = 30) -> str:
        """
        Summarize the given text.
        
        Args:
            text: Text to summarize
            max_length: Maximum length of summary
            min_length: Minimum length of summary
            
        Returns:
            Summarized text
        """
        if not text or len(text.strip()) < 50:
            return text  # Too short to summarize
        
        try:
            if self.model_type == "ollama":
                return self._summarize_ollama(text, max_length)
            else:
                return self._summarize_transformers(text, max_length, min_length)
        except Exception as e:
            logger.error(f"Error during summarization: {e}")
            return self._fallback_summarize(text, max_length)
    
    def _summarize_transformers(self, text: str, max_length: int, min_length: int) -> str:
        """Summarize using transformers pipeline."""
        if not hasattr(self, 'summarizer_pipeline') or self.summarizer_pipeline is None:
            return self._fallback_summarize(text, max_length)
        
        try:
            # Truncate if too long (most models have token limits)
            max_input_length = 1024
            if len(text) > max_input_length:
                text = text[:max_input_length]
            
            result = self.summarizer_pipeline(
                text,
                max_length=max_length,
                min_length=min_length,
                do_sample=False
            )
            
            summary = result[0]['summary_text']
            logger.debug(f"Generated summary (length: {len(summary)})")
            return summary
        except Exception as e:
            logger.warning(f"Transformers summarization failed: {e}")
            return self._fallback_summarize(text, max_length)
    
    def _summarize_ollama(self, text: str, max_length: int) -> str:
        """Summarize using Ollama."""
        try:
            import ollama
            
            prompt = f"""Summarize the following customer inquiry in 2-3 sentences. Focus on the main request or interest:

{text}

Summary:"""
            
            response = ollama.generate(
                model=self.model_name,
                prompt=prompt,
                options={
                    'num_predict': max_length,
                    'temperature': 0.3
                }
            )
            
            summary = response['response'].strip()
            logger.debug(f"Generated summary via Ollama (length: {len(summary)})")
            return summary
        except Exception as e:
            logger.warning(f"Ollama summarization failed: {e}")
            return self._fallback_summarize(text, max_length)
    
    def _fallback_summarize(self, text: str, max_length: int) -> str:
        """
        Fallback extractive summarization using simple sentence selection.
        
        Args:
            text: Text to summarize
            max_length: Maximum length of summary
            
        Returns:
            Simple extractive summary
        """
        import re
        
        # Split into sentences
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if not sentences:
            return text[:max_length]
        
        # Simple heuristic: take first few sentences that fit
        summary_parts = []
        current_length = 0
        
        for sentence in sentences:
            if current_length + len(sentence) <= max_length:
                summary_parts.append(sentence)
                current_length += len(sentence) + 1
            else:
                break
        
        if not summary_parts:
            # If even first sentence is too long, truncate it
            return sentences[0][:max_length] + "..."
        
        summary = ". ".join(summary_parts)
        if len(summary) < len(text):
            summary += "..."
        
        return summary


