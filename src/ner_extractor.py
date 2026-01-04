"""
Medical Named Entity Recognition (NER) Extractor
Extracts medical entities: Symptoms, Diagnosis, Treatment, Prognosis
"""

import spacy
from typing import Dict, List, Set
import re


class MedicalNERExtractor:
    """
    Extract medical entities from clinical text using scispaCy
    """
    
    def __init__(self, model_name: str = "en_core_sci_md"):
        """
        Initialize the NER extractor
        
        Args:
            model_name: Name of the scispaCy model to use
        """
        try:
            self.nlp = spacy.load(model_name)
        except OSError:
            print(f"Model {model_name} not found. Please install it using:")
            print(f"pip install https://s3-us-west-2.amazonaws.com/ai2-s2-scispacy/releases/v0.5.3/{model_name}-0.5.3.tar.gz")
            raise
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """
        Extract medical entities from text
        
        Args:
            text: Medical text to analyze
            
        Returns:
            Dictionary with categorized entities
        """
        doc = self.nlp(text)
        
        # Extract all entities
        entities = {
            "symptoms": set(),
            "diagnosis": set(),
            "treatment": set(),
            "prognosis": set()
        }
        
        # Keywords for categorization
        symptom_keywords = {
            'pain', 'discomfort', 'hurt', 'ache', 'sore', 'swelling', 
            'stiffness', 'tender', 'shock', 'trouble', 'difficulty',
            'backache', 'headache', 'sleeping problems'
        }
        
        diagnosis_keywords = {
            'injury', 'diagnosis', 'condition', 'disease', 'syndrome',
            'whiplash', 'strain', 'sprain', 'fracture', 'trauma'
        }
        
        treatment_keywords = {
            'treatment', 'therapy', 'medication', 'pills', 'sessions',
            'physiotherapy', 'painkillers', 'analgesics', 'exercise',
            'rehabilitation', 'x-ray', 'examination', 'surgery'
        }
        
        prognosis_keywords = {
            'recovery', 'prognosis', 'outlook', 'expect', 'improve',
            'heal', 'better', 'worse', 'long-term', 'permanent',
            'temporary', 'full recovery'
        }
        
        # Extract named entities from spaCy
        for ent in doc.ents:
            entity_text = ent.text.lower()
            
            # Categorize entities
            if any(keyword in entity_text for keyword in symptom_keywords):
                entities["symptoms"].add(ent.text)
            elif any(keyword in entity_text for keyword in diagnosis_keywords):
                entities["diagnosis"].add(ent.text)
            elif any(keyword in entity_text for keyword in treatment_keywords):
                entities["treatment"].add(ent.text)
            elif any(keyword in entity_text for keyword in prognosis_keywords):
                entities["prognosis"].add(ent.text)
        
        # Pattern-based extraction for common medical phrases
        entities = self._extract_patterns(text, entities)
        
        # Convert sets to sorted lists
        return {
            key: sorted(list(values)) for key, values in entities.items()
        }
    
    def _extract_patterns(self, text: str, entities: Dict[str, Set[str]]) -> Dict[str, Set[str]]:
        """
        Extract medical information using regex patterns
        
        Args:
            text: Medical text
            entities: Current entity dictionary
            
        Returns:
            Updated entity dictionary
        """
        text_lower = text.lower()
        
        # Symptom patterns
        symptom_patterns = [
            r'(neck|back|head|shoulder|knee|chest) (pain|ache|discomfort)',
            r'trouble (sleeping|walking|concentrating)',
            r'(occasional|constant|severe|mild) (pain|ache|backache)',
            r'hit .{1,20} (head|neck|back)',
        ]
        
        for pattern in symptom_patterns:
            matches = re.finditer(pattern, text_lower)
            for match in matches:
                entities["symptoms"].add(match.group(0).title())
        
        # Diagnosis patterns
        diagnosis_patterns = [
            r'whiplash (injury|condition)?',
            r'(lower back|neck) (strain|sprain|injury)',
            r'diagnosed with .{1,30}',
        ]
        
        for pattern in diagnosis_patterns:
            matches = re.finditer(pattern, text_lower)
            for match in matches:
                entities["diagnosis"].add(match.group(0).title())
        
        # Treatment patterns
        treatment_patterns = [
            r'\d+ sessions? of (physiotherapy|therapy)',
            r'(painkillers|analgesics|medication)',
            r'physical (examination|exam)',
        ]
        
        for pattern in treatment_patterns:
            matches = re.finditer(pattern, text_lower)
            for match in matches:
                entities["treatment"].add(match.group(0).title())
        
        # Prognosis patterns
        prognosis_patterns = [
            r'full recovery (within|expected|in) .{1,30}',
            r'(improving|better|worse)',
            r'no (signs of|long-term) .{1,30}(damage|impact)',
        ]
        
        for pattern in prognosis_patterns:
            matches = re.finditer(pattern, text_lower)
            for match in matches:
                entities["prognosis"].add(match.group(0).title())
        
        return entities
    
    def extract_patient_info(self, segments: List[Dict[str, str]]) -> Dict[str, any]:
        """
        Extract comprehensive patient information from segmented conversation
        
        Args:
            segments: List of conversation segments
            
        Returns:
            Structured patient information
        """
        # Combine all text for entity extraction
        full_text = " ".join([seg['text'] for seg in segments])
        
        # Extract entities
        entities = self.extract_entities(full_text)
        
        # Extract patient name
        patient_name = self._extract_patient_name(segments)
        
        # Extract current status from patient's last statements
        current_status = self._extract_current_status(segments)
        
        return {
            "Patient_Name": patient_name,
            "Symptoms": entities["symptoms"],
            "Diagnosis": entities["diagnosis"],
            "Treatment": entities["treatment"],
            "Current_Status": current_status,
            "Prognosis": entities["prognosis"]
        }
    
    def _extract_patient_name(self, segments: List[Dict[str, str]]) -> str:
        """
        Extract patient name from conversation
        
        Args:
            segments: List of conversation segments
            
        Returns:
            Patient name or "Unknown"
        """
        # Look for "Ms./Mr./Mrs. [Name]" pattern
        for seg in segments:
            match = re.search(r'(Ms\.|Mr\.|Mrs\.)\s+([A-Z][a-z]+)', seg['text'])
            if match:
                return f"{match.group(1)} {match.group(2)}"
        
        return "Unknown"
    
    def _extract_current_status(self, segments: List[Dict[str, str]]) -> str:
        """
        Extract current patient status from conversation
        
        Args:
            segments: List of conversation segments
            
        Returns:
            Current status description
        """
        # Look for patient statements about current condition
        patient_statements = [seg['text'] for seg in segments if seg['speaker'] == 'patient']
        
        # Look for recent status indicators
        status_keywords = ['now', 'currently', 'still', 'occasional', 'better']
        
        for statement in reversed(patient_statements):
            if any(keyword in statement.lower() for keyword in status_keywords):
                # Extract the relevant part
                if 'occasional' in statement.lower():
                    match = re.search(r'occasional\s+(\w+)', statement, re.IGNORECASE)
                    if match:
                        return f"Occasional {match.group(1)}"
                elif 'better' in statement.lower():
                    return "Improving, occasional discomfort"
        
        return "Stable"


# Example usage
if __name__ == "__main__":
    from utils import load_transcript, segment_by_speaker, format_json_output
    
    # Load sample transcript
    transcript = load_transcript("../data/sample_transcript.txt")
    
    # Segment by speaker
    segments = segment_by_speaker(transcript)
    
    # Extract entities
    extractor = MedicalNERExtractor()
    patient_info = extractor.extract_patient_info(segments)
    
    # Print results
    print("Medical NER Extraction Results:")
    print("=" * 50)
    print(format_json_output(patient_info))
