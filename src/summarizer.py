"""
Text Summarization for Medical Transcripts
Generates concise summaries of medical conversations
"""

import spacy
from typing import List, Dict
from collections import Counter


class MedicalSummarizer:
    """
    Create concise summaries from medical transcripts
    """
    
    def __init__(self, model_name: str = "en_core_sci_md"):
        """
        Initialize the summarizer
        
        Args:
            model_name: Name of the spaCy model to use
        """
        try:
            self.nlp = spacy.load(model_name)
        except OSError:
            print(f"Model {model_name} not found. Please install it using:")
            print(f"pip install https://s3-us-west-2.amazonaws.com/ai2-s2-scispacy/releases/v0.5.3/{model_name}-0.5.3.tar.gz")
            raise
    
    def summarize(self, text: str, num_sentences: int = 5) -> str:
        """
        Generate extractive summary of the text
        
        Args:
            text: Medical transcript to summarize
            num_sentences: Number of sentences in summary
            
        Returns:
            Summary text
        """
        doc = self.nlp(text)
        
        # Extract sentences
        sentences = [sent.text.strip() for sent in doc.sents]
        
        if len(sentences) <= num_sentences:
            return text
        
        # Score sentences by importance
        sentence_scores = self._score_sentences(doc, sentences)
        
        # Get top N sentences
        top_sentences = sorted(
            sentence_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )[:num_sentences]
        
        # Sort by original order
        top_sentences = sorted(top_sentences, key=lambda x: sentences.index(x[0]))
        
        # Create summary
        summary = " ".join([sent for sent, score in top_sentences])
        
        return summary
    
    def _score_sentences(self, doc, sentences: List[str]) -> Dict[str, float]:
        """
        Score sentences by importance
        
        Args:
            doc: spaCy doc object
            sentences: List of sentences
            
        Returns:
            Dictionary of sentence scores
        """
        # Calculate word frequencies (excluding stop words)
        word_freq = Counter()
        
        for token in doc:
            if not token.is_stop and not token.is_punct and token.is_alpha:
                word_freq[token.text.lower()] += 1
        
        # Normalize frequencies
        max_freq = max(word_freq.values()) if word_freq else 1
        for word in word_freq:
            word_freq[word] = word_freq[word] / max_freq
        
        # Score sentences
        sentence_scores = {}
        
        for sent_text in sentences:
            sent_doc = self.nlp(sent_text)
            score = 0
            
            for token in sent_doc:
                if token.text.lower() in word_freq:
                    score += word_freq[token.text.lower()]
            
            # Bonus for medical keywords
            medical_bonus = self._medical_importance_score(sent_text)
            
            sentence_scores[sent_text] = score + medical_bonus
        
        return sentence_scores
    
    def _medical_importance_score(self, sentence: str) -> float:
        """
        Calculate importance score based on medical keywords
        
        Args:
            sentence: Sentence to score
            
        Returns:
            Importance score
        """
        sentence_lower = sentence.lower()
        
        # High-priority medical terms
        high_priority = [
            'diagnosis', 'treatment', 'injury', 'recovery', 'prognosis',
            'whiplash', 'accident', 'pain', 'examination', 'physiotherapy'
        ]
        
        # Medium-priority terms
        medium_priority = [
            'symptoms', 'patient', 'condition', 'medical', 'therapy',
            'weeks', 'months', 'improvement'
        ]
        
        score = 0
        
        for term in high_priority:
            if term in sentence_lower:
                score += 2.0
        
        for term in medium_priority:
            if term in sentence_lower:
                score += 1.0
        
        return score
    
    def create_structured_summary(self, segments: List[Dict[str, str]]) -> str:
        """
        Create a structured summary from segmented conversation
        
        Args:
            segments: List of conversation segments
            
        Returns:
            Structured summary
        """
        # Combine patient statements
        patient_text = " ".join([
            seg['text'] for seg in segments if seg['speaker'] == 'patient'
        ])
        
        # Combine physician statements
        physician_text = " ".join([
            seg['text'] for seg in segments if seg['speaker'] == 'physician'
        ])
        
        # Get notes
        notes = [seg['text'] for seg in segments if seg['speaker'] == 'note']
        
        # Summarize each part
        patient_summary = self.summarize(patient_text, num_sentences=2)
        physician_summary = self.summarize(physician_text, num_sentences=2)
        
        # Create structured summary
        summary_parts = []
        
        if patient_summary:
            summary_parts.append(f"Patient Report: {patient_summary}")
        
        if physician_summary:
            summary_parts.append(f"Physician Assessment: {physician_summary}")
        
        if notes:
            summary_parts.append(f"Notes: {' '.join(notes)}")
        
        return "\n\n".join(summary_parts)


# Example usage
if __name__ == "__main__":
    from utils import load_transcript, segment_by_speaker
    
    # Load sample transcript
    transcript = load_transcript("../data/sample_transcript.txt")
    
    # Create summarizer
    summarizer = MedicalSummarizer()
    
    # Generate summary
    summary = summarizer.summarize(transcript, num_sentences=5)
    
    print("Medical Summary:")
    print("=" * 50)
    print(summary)
    print("\n")
    
    # Structured summary
    segments = segment_by_speaker(transcript)
    structured_summary = summarizer.create_structured_summary(segments)
    
    print("Structured Summary:")
    print("=" * 50)
    print(structured_summary)
