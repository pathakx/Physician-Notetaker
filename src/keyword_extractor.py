"""
Medical Keyword Extraction
Identifies important medical phrases and terms
"""

from typing import List, Dict, Set
from sklearn.feature_extraction.text import TfidfVectorizer
import re


class KeywordExtractor:
    """
    Extract important medical keywords and phrases from text
    """
    
    def __init__(self):
        """Initialize the keyword extractor"""
        # Medical vocabulary
        self.medical_terms = {
            'whiplash', 'injury', 'physiotherapy', 'painkillers', 'accident',
            'pain', 'recovery', 'treatment', 'examination', 'diagnosis',
            'symptoms', 'prognosis', 'patient', 'physician', 'therapy',
            'cervical', 'lumbar', 'spine', 'range of motion', 'tenderness',
            'mobility', 'stiffness', 'discomfort', 'analgesics'
        }
    
    def extract_keywords(self, text: str, top_n: int = 10) -> List[str]:
        """
        Extract top N keywords using TF-IDF
        
        Args:
            text: Medical text to analyze
            top_n: Number of top keywords to return
            
        Returns:
            List of top keywords
        """
        # Preprocess text
        sentences = self._split_sentences(text)
        
        if len(sentences) < 2:
            # Fallback to simple extraction for very short text
            return self._extract_medical_terms(text)
        
        # Use TF-IDF
        vectorizer = TfidfVectorizer(
            max_features=top_n * 2,
            ngram_range=(1, 3),  # Unigrams to trigrams
            stop_words='english'
        )
        
        try:
            tfidf_matrix = vectorizer.fit_transform(sentences)
            feature_names = vectorizer.get_feature_names_out()
            
            # Calculate average TF-IDF scores
            avg_scores = tfidf_matrix.mean(axis=0).A1
            
            # Get top keywords
            top_indices = avg_scores.argsort()[-top_n:][::-1]
            keywords = [feature_names[i] for i in top_indices]
            
            # Filter for medical relevance
            keywords = self._filter_medical_keywords(keywords)
            
            # Add missing important medical terms
            keywords = self._add_medical_terms(text, keywords, top_n)
            
            return keywords[:top_n]
        
        except ValueError:
            # Fallback if TF-IDF fails
            return self._extract_medical_terms(text)
    
    def extract_phrases(self, text: str) -> List[str]:
        """
        Extract important medical phrases using patterns
        
        Args:
            text: Medical text to analyze
            
        Returns:
            List of medical phrases
        """
        phrases = set()
        text_lower = text.lower()
        
        # Medical phrase patterns
        patterns = [
            r'whiplash injury',
            r'\d+ sessions? of \w+',
            r'(neck|back|head|chest) (pain|ache|injury)',
            r'physical (examination|exam)',
            r'full recovery',
            r'range of (motion|movement)',
            r'(car|traffic) accident',
            r'(occasional|constant|severe) (pain|discomfort)',
            r'physiotherapy sessions?',
            r'long-term (damage|impact|effects?)',
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, text_lower)
            for match in matches:
                phrases.add(match.group(0))
        
        return sorted(list(phrases))
    
    def _split_sentences(self, text: str) -> List[str]:
        """
        Split text into sentences
        
        Args:
            text: Input text
            
        Returns:
            List of sentences
        """
        # Simple sentence splitting
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _filter_medical_keywords(self, keywords: List[str]) -> List[str]:
        """
        Filter keywords to keep only medically relevant ones
        
        Args:
            keywords: List of candidate keywords
            
        Returns:
            Filtered list of keywords
        """
        filtered = []
        
        # Common non-medical words to exclude
        exclude_words = {
            'good', 'morning', 'thank', 'welcome', 'yes', 'no',
            'doctor', 'patient', 'ms', 'mr', 'mrs'
        }
        
        for keyword in keywords:
            # Keep if contains medical terms or is compound phrase
            if (any(term in keyword.lower() for term in self.medical_terms) or
                len(keyword.split()) > 1):
                if keyword.lower() not in exclude_words:
                    filtered.append(keyword)
        
        return filtered
    
    def _extract_medical_terms(self, text: str) -> List[str]:
        """
        Simple extraction of known medical terms
        
        Args:
            text: Medical text
            
        Returns:
            List of medical terms found
        """
        text_lower = text.lower()
        found_terms = []
        
        for term in self.medical_terms:
            if term in text_lower:
                found_terms.append(term)
        
        return found_terms
    
    def _add_medical_terms(self, text: str, keywords: List[str], max_count: int) -> List[str]:
        """
        Add important medical terms that might be missed by TF-IDF
        
        Args:
            text: Original text
            keywords: Current keyword list
            max_count: Maximum number of keywords
            
        Returns:
            Enhanced keyword list
        """
        text_lower = text.lower()
        
        # Priority medical terms to ensure inclusion
        priority_terms = [
            'whiplash injury', 'physiotherapy', 'car accident',
            'neck pain', 'back pain', 'full recovery'
        ]
        
        for term in priority_terms:
            if term in text_lower and term not in keywords:
                keywords.append(term)
                if len(keywords) >= max_count:
                    break
        
        return keywords


# Example usage
if __name__ == "__main__":
    from utils import load_transcript, format_json_output
    
    # Load sample transcript
    transcript = load_transcript("../data/sample_transcript.txt")
    
    # Extract keywords
    extractor = KeywordExtractor()
    keywords = extractor.extract_keywords(transcript, top_n=10)
    phrases = extractor.extract_phrases(transcript)
    
    # Print results
    print("Keyword Extraction Results:")
    print("=" * 50)
    print("\nTop Keywords:")
    print(format_json_output({"keywords": keywords}))
    print("\nMedical Phrases:")
    print(format_json_output({"phrases": phrases}))
