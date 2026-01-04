"""
Sentiment and Intent Analysis for Medical Conversations
Classifies patient sentiment and detects intent
"""

from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
from typing import Dict, List
import re


class SentimentIntentAnalyzer:
    """
    Analyze patient sentiment and intent from conversation
    """
    
    def __init__(self, model_name: str = "distilbert-base-uncased-finetuned-sst-2-english"):
        """
        Initialize the sentiment analyzer
        
        Args:
            model_name: Name of the transformer model to use
        """
        print(f"Loading sentiment model: {model_name}...")
        self.sentiment_pipeline = pipeline(
            "sentiment-analysis",
            model=model_name,
            tokenizer=model_name
        )
        print("Model loaded successfully!")
    
    def analyze_sentiment(self, text: str) -> Dict[str, any]:
        """
        Analyze sentiment of text
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with sentiment and confidence
        """
        # Get sentiment from model
        result = self.sentiment_pipeline(text[:512])[0]  # Limit to 512 tokens
        
        # Map to medical sentiment categories
        sentiment = self._map_to_medical_sentiment(text, result)
        
        return {
            "sentiment": sentiment,
            "confidence": round(result['score'], 3),
            "raw_label": result['label']
        }
    
    def detect_intent(self, text: str) -> str:
        """
        Detect patient intent from text
        
        Args:
            text: Patient statement
            
        Returns:
            Detected intent
        """
        text_lower = text.lower()
        
        # Intent patterns
        intent_patterns = {
            "Seeking reassurance": [
                r'(worried|concern|afraid|anxious|hope)',
                r'will (i|it) (be|get) (better|worse)',
                r"don't need to worry",
                r'should i be concerned',
            ],
            "Reporting symptoms": [
                r'(pain|hurt|ache|discomfort|stiff)',
                r'(feel|feeling) (pain|discomfort)',
                r'my (neck|back|head) (hurts|aches)',
                r'(occasional|constant|severe)',
            ],
            "Expressing concern": [
                r'(worried|concern|afraid)',
                r'affecting me in the future',
                r'long-term (impact|damage|effects)',
            ],
            "Asking questions": [
                r'\?$',
                r'(what|when|where|why|how|will|can|should)',
                r'do (i|you)',
            ],
            "Providing history": [
                r'(was|had|happened|went to)',
                r'(accident|injury|treatment)',
                r'(weeks|months|days) (ago|after)',
            ],
            "Expressing relief": [
                r'(relief|glad|happy|better|good to hear)',
                r'thank you',
            ]
        }
        
        # Check patterns
        for intent, patterns in intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    return intent
        
        return "General statement"
    
    def analyze_patient_statements(self, segments: List[Dict[str, str]]) -> List[Dict[str, any]]:
        """
        Analyze all patient statements
        
        Args:
            segments: List of conversation segments
            
        Returns:
            List of analyzed statements
        """
        patient_statements = [
            seg for seg in segments if seg['speaker'] == 'patient'
        ]
        
        analyzed = []
        
        for statement in patient_statements:
            sentiment_result = self.analyze_sentiment(statement['text'])
            intent = self.detect_intent(statement['text'])
            
            analyzed.append({
                "text": statement['text'],
                "sentiment": sentiment_result['sentiment'],
                "confidence": sentiment_result['confidence'],
                "intent": intent
            })
        
        return analyzed
    
    def get_overall_sentiment(self, segments: List[Dict[str, str]]) -> Dict[str, any]:
        """
        Get overall patient sentiment from conversation
        
        Args:
            segments: List of conversation segments
            
        Returns:
            Overall sentiment analysis
        """
        analyzed = self.analyze_patient_statements(segments)
        
        if not analyzed:
            return {"sentiment": "Neutral", "intent": "None"}
        
        # Count sentiments
        sentiment_counts = {}
        intent_counts = {}
        
        for item in analyzed:
            sentiment = item['sentiment']
            intent = item['intent']
            
            sentiment_counts[sentiment] = sentiment_counts.get(sentiment, 0) + 1
            intent_counts[intent] = intent_counts.get(intent, 0) + 1
        
        # Get most common
        most_common_sentiment = max(sentiment_counts, key=sentiment_counts.get)
        most_common_intent = max(intent_counts, key=intent_counts.get)
        
        return {
            "sentiment": most_common_sentiment,
            "intent": most_common_intent,
            "sentiment_distribution": sentiment_counts,
            "intent_distribution": intent_counts,
            "detailed_analysis": analyzed
        }
    
    def _map_to_medical_sentiment(self, text: str, sentiment_result: Dict) -> str:
        """
        Map general sentiment to medical-specific categories
        
        Args:
            text: Original text
            sentiment_result: Result from sentiment model
            
        Returns:
            Medical sentiment label
        """
        label = sentiment_result['label']
        score = sentiment_result['score']
        text_lower = text.lower()
        
        # Keywords for anxiety/concern
        anxiety_keywords = [
            'worried', 'concern', 'afraid', 'anxious', 'nervous',
            'trouble', 'difficult', 'bad', 'rough', 'pain'
        ]
        
        # Keywords for reassurance
        reassured_keywords = [
            'better', 'relief', 'good', 'improving', 'positive',
            'glad', 'thank', 'appreciate'
        ]
        
        # Check for anxiety indicators
        if any(keyword in text_lower for keyword in anxiety_keywords):
            if label == 'NEGATIVE' or score > 0.6:
                return "Anxious"
        
        # Check for reassurance indicators
        if any(keyword in text_lower for keyword in reassured_keywords):
            if label == 'POSITIVE' or score > 0.6:
                return "Reassured"
        
        # Default mapping
        if label == 'POSITIVE':
            if score > 0.7:
                return "Reassured"
            else:
                return "Neutral"
        elif label == 'NEGATIVE':
            if score > 0.7:
                return "Anxious"
            else:
                return "Neutral"
        
        return "Neutral"


# Example usage
if __name__ == "__main__":
    from utils import load_transcript, segment_by_speaker, format_json_output
    
    # Load sample transcript
    transcript = load_transcript("../data/sample_transcript.txt")
    segments = segment_by_speaker(transcript)
    
    # Analyze sentiment
    analyzer = SentimentIntentAnalyzer()
    
    # Analyze a single patient statement
    sample_text = "I'm a bit worried about my back pain, but I hope it gets better soon."
    result = analyzer.analyze_sentiment(sample_text)
    intent = analyzer.detect_intent(sample_text)
    
    print("Single Statement Analysis:")
    print("=" * 50)
    print(f"Text: {sample_text}")
    print(format_json_output({"sentiment": result['sentiment'], "intent": intent}))
    print("\n")
    
    # Analyze entire conversation
    overall = analyzer.get_overall_sentiment(segments)
    
    print("Overall Sentiment Analysis:")
    print("=" * 50)
    print(format_json_output(overall))
