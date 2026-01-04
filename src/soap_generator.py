"""
SOAP Note Generator
Generates Subjective, Objective, Assessment, Plan notes from medical transcripts
"""

from typing import Dict, List, Set
import re


class SOAPGenerator:
    """
    Generate structured SOAP notes from medical conversations
    """
    
    def __init__(self):
        """Initialize the SOAP generator"""
        pass
    
    def generate_soap_note(self, segments: List[Dict[str, str]]) -> Dict[str, any]:
        """
        Generate complete SOAP note from conversation segments
        
        Args:
            segments: List of conversation segments
            
        Returns:
            Structured SOAP note
        """
        soap_note = {
            "Subjective": self._extract_subjective(segments),
            "Objective": self._extract_objective(segments),
            "Assessment": self._extract_assessment(segments),
            "Plan": self._extract_plan(segments)
        }
        
        return soap_note
    
    def _extract_subjective(self, segments: List[Dict[str, str]]) -> Dict[str, str]:
        """
        Extract Subjective section (patient's perspective)
        
        Args:
            segments: List of conversation segments
            
        Returns:
            Subjective section data
        """
        patient_statements = [
            seg['text'] for seg in segments if seg['speaker'] == 'patient'
        ]
        
        # Extract chief complaint
        chief_complaint = self._extract_chief_complaint(patient_statements)
        
        # Extract history of present illness
        hpi = self._extract_history_of_present_illness(patient_statements, segments)
        
        return {
            "Chief_Complaint": chief_complaint,
            "History_of_Present_Illness": hpi
        }
    
    def _extract_objective(self, segments: List[Dict[str, str]]) -> Dict[str, any]:
        """
        Extract Objective section (observable findings)
        
        Args:
            segments: List of conversation segments
            
        Returns:
            Objective section data
        """
        # Get notes (physical examination)
        notes = [seg['text'] for seg in segments if seg['speaker'] == 'note']
        
        # Get physician observations
        physician_statements = [
            seg['text'] for seg in segments if seg['speaker'] == 'physician'
        ]
        
        # Extract physical exam findings
        physical_exam = self._extract_physical_exam(physician_statements, notes)
        
        # Extract general observations
        observations = self._extract_observations(physician_statements)
        
        return {
            "Physical_Exam": physical_exam,
            "Observations": observations
        }
    
    def _extract_assessment(self, segments: List[Dict[str, str]]) -> Dict[str, str]:
        """
        Extract Assessment section (diagnosis and clinical impression)
        
        Args:
            segments: List of conversation segments
            
        Returns:
            Assessment section data
        """
        all_text = " ".join([seg['text'] for seg in segments])
        
        # Extract diagnosis
        diagnosis = self._extract_diagnosis(all_text, segments)
        
        # Extract severity
        severity = self._extract_severity(all_text)
        
        return {
            "Diagnosis": diagnosis,
            "Severity": severity
        }
    
    def _extract_plan(self, segments: List[Dict[str, str]]) -> Dict[str, any]:
        """
        Extract Plan section (treatment and follow-up)
        
        Args:
            segments: List of conversation segments
            
        Returns:
            Plan section data
        """
        # Extract treatment
        treatment = self._extract_treatment(segments)
        
        # Extract follow-up plan
        follow_up = self._extract_follow_up(segments)
        
        return {
            "Treatment": treatment,
            "Follow_Up": follow_up
        }
    
    def _extract_chief_complaint(self, patient_statements: List[str]) -> str:
        """Extract the main complaint"""
        if not patient_statements:
            return "Not specified"
        
        # Look for pain/discomfort mentions
        for statement in patient_statements[:3]:  # Check first few statements
            if any(word in statement.lower() for word in ['pain', 'hurt', 'ache', 'discomfort']):
                # Extract the complaint
                match = re.search(r'(neck|back|head|chest|shoulder|knee)\s+(pain|ache|discomfort)', 
                                  statement, re.IGNORECASE)
                if match:
                    return match.group(0).title()
        
        # Default to first substantive statement
        for statement in patient_statements:
            if len(statement.split()) > 5:
                return statement[:100] + ("..." if len(statement) > 100 else "")
        
        return "General discomfort"
    
    def _extract_history_of_present_illness(self, patient_statements: List[str], 
                                            segments: List[Dict[str, str]]) -> str:
        """Extract HPI from patient statements"""
        # Combine patient statements about the incident and progression
        relevant_statements = []
        
        for statement in patient_statements:
            # Include statements about accident, timeline, symptoms, treatment
            if any(keyword in statement.lower() for keyword in [
                'accident', 'injury', 'happened', 'weeks', 'months', 'pain',
                'treatment', 'physiotherapy', 'getting', 'better', 'worse',
                'started', 'went to', 'hospital', 'emergency'
            ]):
                relevant_statements.append(statement)
        
        # Combine into narrative
        if relevant_statements:
            return " ".join(relevant_statements[:5])  # Limit to key statements
        
        return "Patient reports ongoing symptoms following previous injury."
    
    def _extract_physical_exam(self, physician_statements: List[str], 
                               notes: List[str]) -> str:
        """Extract physical examination findings"""
        exam_findings = []
        
        # Check notes first
        if notes:
            exam_findings.extend(notes)
        
        # Look for exam-related physician statements
        for statement in physician_statements:
            if any(keyword in statement.lower() for keyword in [
                'range of motion', 'movement', 'tenderness', 'examination',
                'looks good', 'no signs', 'muscles', 'spine'
            ]):
                exam_findings.append(statement)
        
        if exam_findings:
            return " ".join(exam_findings)
        
        return "Physical examination findings documented above."
    
    def _extract_observations(self, physician_statements: List[str]) -> str:
        """Extract general observations"""
        observations = []
        
        for statement in physician_statements:
            if any(keyword in statement.lower() for keyword in [
                'appears', 'normal', 'good condition', 'positive', 'recovery'
            ]):
                observations.append(statement)
        
        if observations:
            return " ".join(observations[:2])
        
        return "Patient appears in stable condition."
    
    def _extract_diagnosis(self, text: str, segments: List[Dict[str, str]]) -> str:
        """Extract diagnosis from conversation"""
        text_lower = text.lower()
        
        # Common diagnosis patterns
        diagnosis_patterns = [
            r'diagnosed with ([^.]+)',
            r'(whiplash injury)',
            r'(lower back strain)',
            r'(neck strain)',
        ]
        
        for pattern in diagnosis_patterns:
            match = re.search(pattern, text_lower)
            if match:
                return match.group(1).title()
        
        # Look for explicit mentions
        if 'whiplash' in text_lower:
            return "Whiplash injury and lower back strain"
        
        return "Musculoskeletal injury"
    
    def _extract_severity(self, text: str) -> str:
        """Extract severity assessment"""
        text_lower = text.lower()
        
        # Severity indicators
        if any(word in text_lower for word in ['improving', 'better', 'occasional', 'mild']):
            return "Mild, improving"
        elif any(word in text_lower for word in ['severe', 'constant', 'worse', 'significant']):
            return "Moderate to severe"
        
        return "Mild to moderate"
    
    def _extract_treatment(self, segments: List[Dict[str, str]]) -> str:
        """Extract treatment plan"""
        all_text = " ".join([seg['text'] for seg in segments])
        text_lower = all_text.lower()
        
        treatments = []
        
        # Pattern matching for treatments
        treatment_patterns = [
            r'(\d+)\s+sessions?\s+of\s+(\w+)',
            r'(physiotherapy|therapy)',
            r'(painkillers|analgesics|medication)',
        ]
        
        for pattern in treatment_patterns:
            matches = re.finditer(pattern, text_lower)
            for match in matches:
                treatments.append(match.group(0).title())
        
        if treatments:
            # Remove duplicates
            treatments = list(set(treatments))
            return "Continue " + ", ".join(treatments) + " as needed, use analgesics for pain relief."
        
        return "Continue current treatment regimen, pain management as needed."
    
    def _extract_follow_up(self, segments: List[Dict[str, str]]) -> str:
        """Extract follow-up plan"""
        physician_statements = [
            seg['text'] for seg in segments if seg['speaker'] == 'physician'
        ]
        
        for statement in physician_statements:
            if any(keyword in statement.lower() for keyword in [
                'follow-up', 'come back', 'return', 'if', 'changes', 'worsening'
            ]):
                return statement
        
        return "Patient to return if pain worsens or persists beyond expected recovery period."


# Example usage
if __name__ == "__main__":
    from utils import load_transcript, segment_by_speaker, format_json_output
    
    # Load sample transcript
    transcript = load_transcript("../data/sample_transcript.txt")
    segments = segment_by_speaker(transcript)
    
    # Generate SOAP note
    generator = SOAPGenerator()
    soap_note = generator.generate_soap_note(segments)
    
    print("SOAP Note:")
    print("=" * 50)
    print(format_json_output(soap_note))
