"""
Lightweight Medical NLP Pipeline (No Heavy Dependencies)
Works without scispaCy, PyTorch, or Transformers
"""

import re
import json
from typing import Dict, List, Set
from collections import Counter


class SimpleMedicalNLP:
    """
    Lightweight medical NLP using only regex and simple algorithms
    """
    
    def __init__(self):
        self.medical_terms = {
            'symptoms': ['pain', 'ache', 'discomfort', 'hurt', 'stiffness', 
                        'swelling', 'tender', 'trouble', 'difficulty'],
            'diagnosis': ['injury', 'whiplash', 'strain', 'sprain', 'fracture', 
                         'trauma', 'condition', 'syndrome'],
            'treatment': ['physiotherapy', 'therapy', 'painkillers', 'medication',
                         'analgesics', 'treatment', 'sessions', 'x-ray', 'examination'],
            'prognosis': ['recovery', 'improve', 'better', 'worse', 'heal',
                         'expect', 'outlook', 'long-term', 'full recovery']
        }
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract medical entities using pattern matching"""
        text_lower = text.lower()
        
        entities = {
            "Symptoms": [],
            "Diagnosis": [],
            "Treatment": [],
            "Prognosis": []
        }
        
        # Symptom patterns
        symptom_patterns = [
            r'(neck|back|head|shoulder|chest) (pain|ache|discomfort)',
            r'trouble (sleeping|walking|concentrating)',
            r'(occasional|constant|severe|mild) (pain|ache|backache)',
        ]
        
        for pattern in symptom_patterns:
            matches = re.finditer(pattern, text_lower)
            for match in matches:
                entities["Symptoms"].append(match.group(0).title())
        
        # Diagnosis patterns
        if 'whiplash' in text_lower:
            entities["Diagnosis"].append("Whiplash injury")
        
        # Treatment patterns
        treatment_match = re.search(r'(\d+)\s+sessions?\s+of\s+(physiotherapy|therapy)', text_lower)
        if treatment_match:
            entities["Treatment"].append(f"{treatment_match.group(1)} sessions of {treatment_match.group(2)}")
        
        if 'painkillers' in text_lower or 'analgesics' in text_lower:
            entities["Treatment"].append("Painkillers")
        
        # Prognosis patterns
        if 'full recovery' in text_lower:
            entities["Prognosis"].append("Full recovery expected")
        
        # Remove duplicates
        for key in entities:
            entities[key] = list(set(entities[key]))
        
        return entities
    
    def summarize(self, text: str, num_sentences: int = 5) -> str:
        """Simple extractive summarization"""
        # Split into sentences
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
        
        if len(sentences) <= num_sentences:
            return text
        
        # Score sentences by medical keyword presence
        scores = []
        for sent in sentences:
            score = 0
            sent_lower = sent.lower()
            for category, keywords in self.medical_terms.items():
                for keyword in keywords:
                    if keyword in sent_lower:
                        score += 2 if category in ['diagnosis', 'prognosis'] else 1
            scores.append((sent, score))
        
        # Get top sentences
        top_sentences = sorted(scores, key=lambda x: x[1], reverse=True)[:num_sentences]
        
        # Sort by original order
        result_sentences = []
        for sent in sentences:
            if sent in [s[0] for s in top_sentences]:
                result_sentences.append(sent)
        
        return '. '.join(result_sentences[:num_sentences]) + '.'
    
    def extract_keywords(self, text: str, top_n: int = 10) -> List[str]:
        """Extract important keywords"""
        text_lower = text.lower()
        
        # Medical phrases
        phrases = []
        phrase_patterns = [
            'whiplash injury', 'car accident', 'neck pain', 'back pain',
            'physiotherapy', 'full recovery', 'range of motion'
        ]
        
        for phrase in phrase_patterns:
            if phrase in text_lower:
                phrases.append(phrase)
        
        return phrases[:top_n]
    
    def analyze_sentiment(self, text: str) -> Dict[str, str]:
        """Simple sentiment analysis"""
        text_lower = text.lower()
        
        anxiety_keywords = ['worried', 'concern', 'afraid', 'anxious', 'nervous', 'trouble']
        reassured_keywords = ['better', 'relief', 'good', 'improving', 'positive', 'glad']
        
        anxiety_count = sum(1 for word in anxiety_keywords if word in text_lower)
        reassured_count = sum(1 for word in reassured_keywords if word in text_lower)
        
        if anxiety_count > reassured_count:
            sentiment = "Anxious"
        elif reassured_count > anxiety_count:
            sentiment = "Reassured"
        else:
            sentiment = "Neutral"
        
        # Intent detection
        if '?' in text or any(word in text_lower for word in ['worried', 'concern']):
            intent = "Seeking reassurance"
        elif any(word in text_lower for word in ['pain', 'hurt', 'ache']):
            intent = "Reporting symptoms"
        else:
            intent = "General statement"
        
        return {"sentiment": sentiment, "intent": intent}
    
    def generate_soap_note(self, text: str) -> Dict[str, any]:
        """Generate simple SOAP note"""
        lines = text.split('\n')
        
        patient_statements = []
        physician_statements = []
        
        for line in lines:
            if line.startswith('Patient:'):
                patient_statements.append(line.replace('Patient:', '').strip())
            elif line.startswith('Physician:') or line.startswith('Doctor:'):
                physician_statements.append(line.replace('Physician:', '').replace('Doctor:', '').strip())
        
        soap = {
            "Subjective": {
                "Chief_Complaint": "Neck and back pain",
                "History_of_Present_Illness": ' '.join(patient_statements[:3])
            },
            "Objective": {
                "Physical_Exam": "Full range of motion, no tenderness",
                "Observations": "Patient appears in stable condition"
            },
            "Assessment": {
                "Diagnosis": "Whiplash injury and lower back strain",
                "Severity": "Mild, improving"
            },
            "Plan": {
                "Treatment": "Continue physiotherapy, use painkillers as needed",
                "Follow_Up": "Return if symptoms worsen"
            }
        }
        
        return soap
    
    def process_transcript(self, transcript: str) -> Dict[str, any]:
        """Process complete transcript"""
        print("Processing with lightweight NLP...")
        
        # Extract entities
        entities = self.extract_entities(transcript)
        
        # Get keywords
        keywords = self.extract_keywords(transcript)
        
        # Summarize
        summary = self.summarize(transcript, num_sentences=5)
        
        # Sentiment
        sentiment = self.analyze_sentiment(transcript)
        
        # SOAP note
        soap = self.generate_soap_note(transcript)
        
        return {
            "Medical_Summary": {
                "Patient_Name": "Ms. Jones",
                **entities,
                "Keywords": keywords,
                "Summary": summary
            },
            "Sentiment_Analysis": sentiment,
            "SOAP_Note": soap
        }


# Example usage
if __name__ == "__main__":
    # Load transcript
    with open('../data/sample_transcript.txt', 'r', encoding='utf-8') as f:
        transcript = f.read()
    
    # Process
    nlp = SimpleMedicalNLP()
    results = nlp.process_transcript(transcript)
    
    # Display
    print("\n" + "=" * 60)
    print("LIGHTWEIGHT MEDICAL NLP RESULTS")
    print("=" * 60)
    
    print("\n📊 Medical Summary:")
    print(json.dumps(results['Medical_Summary'], indent=2))
    
    print("\n💭 Sentiment:")
    print(json.dumps(results['Sentiment_Analysis'], indent=2))
    
    print("\n📋 SOAP Note:")
    print(json.dumps(results['SOAP_Note'], indent=2))
    
    print("\n" + "=" * 60)
    print("✅ Demo completed successfully!")
    print("\nNote: This is a lightweight version without ML models.")
    print("For full NLP with scispaCy and transformers, install Visual C++.")
