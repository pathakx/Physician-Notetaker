"""
Main Medical Transcription NLP Pipeline
Integrates all components for end-to-end processing
"""

import sys
import os

# Configure UTF-8 encoding for Windows console
if sys.platform == 'win32':
    try:
        # Try to reconfigure stdout with UTF-8 encoding
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    except:
        pass  # If it fails, fall back to default

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ner_extractor import MedicalNERExtractor
from summarizer import MedicalSummarizer
from keyword_extractor import KeywordExtractor
from sentiment_analyzer import SentimentIntentAnalyzer
from soap_generator import SOAPGenerator
from utils import (
    load_transcript, 
    segment_by_speaker, 
    format_json_output,
    save_json
)
from typing import Dict, Optional


class MedicalTranscriptionPipeline:
    """
    Complete pipeline for medical transcription analysis
    """
    
    def __init__(self, 
                 use_sentiment: bool = True,
                 use_soap: bool = True):
        """
        Initialize the pipeline
        
        Args:
            use_sentiment: Whether to include sentiment analysis (slower)
            use_soap: Whether to generate SOAP notes
        """
        print("Initializing Medical Transcription Pipeline...")
        
        # Core components
        print("Loading NER extractor...")
        self.ner_extractor = MedicalNERExtractor()
        
        print("Loading summarizer...")
        self.summarizer = MedicalSummarizer()
        
        print("Loading keyword extractor...")
        self.keyword_extractor = KeywordExtractor()
        
        # Optional components
        self.sentiment_analyzer = None
        if use_sentiment:
            print("Loading sentiment analyzer...")
            self.sentiment_analyzer = SentimentIntentAnalyzer()
        
        self.soap_generator = None
        if use_soap:
            print("Loading SOAP generator...")
            self.soap_generator = SOAPGenerator()
        
        print("Pipeline initialized successfully!\n")
    
    def process_transcript(self, 
                          transcript: str,
                          output_file: Optional[str] = None) -> Dict[str, any]:
        """
        Process a medical transcript through the full pipeline
        
        Args:
            transcript: Medical conversation transcript
            output_file: Optional path to save results
            
        Returns:
            Complete analysis results
        """
        print("Processing transcript...")
        
        # Segment by speaker
        segments = segment_by_speaker(transcript)
        print(f"Segmented into {len(segments)} parts")
        
        # 1. Named Entity Recognition & Medical Summarization
        print("\n1. Extracting medical entities...")
        patient_info = self.ner_extractor.extract_patient_info(segments)
        
        # 2. Keyword Extraction
        print("2. Extracting keywords...")
        keywords = self.keyword_extractor.extract_keywords(transcript, top_n=10)
        phrases = self.keyword_extractor.extract_phrases(transcript)
        
        # 3. Text Summarization
        print("3. Generating summary...")
        summary = self.summarizer.summarize(transcript, num_sentences=5)
        structured_summary = self.summarizer.create_structured_summary(segments)
        
        # Compile medical NLP results
        medical_nlp_results = {
            **patient_info,
            "Keywords": keywords,
            "Medical_Phrases": phrases,
            "Summary": summary,
            "Structured_Summary": structured_summary
        }
        
        # 4. Sentiment & Intent Analysis (optional)
        sentiment_results = None
        if self.sentiment_analyzer:
            print("4. Analyzing sentiment and intent...")
            sentiment_results = self.sentiment_analyzer.get_overall_sentiment(segments)
        
        # 5. SOAP Note Generation (optional)
        soap_note = None
        if self.soap_generator:
            print("5. Generating SOAP note...")
            soap_note = self.soap_generator.generate_soap_note(segments)
        
        # Compile all results
        results = {
            "Medical_NLP_Summary": medical_nlp_results,
            "Sentiment_Analysis": sentiment_results,
            "SOAP_Note": soap_note
        }
        
        # Save to file if requested
        if output_file:
            save_json(results, output_file)
            print(f"\nResults saved to: {output_file}")
        
        print("\nProcessing complete!")
        return results
    
    def process_file(self, 
                    filepath: str,
                    output_file: Optional[str] = None) -> Dict[str, any]:
        """
        Process a transcript file
        
        Args:
            filepath: Path to transcript file
            output_file: Optional path to save results
            
        Returns:
            Complete analysis results
        """
        print(f"Loading transcript from: {filepath}\n")
        transcript = load_transcript(filepath)
        
        return self.process_transcript(transcript, output_file)


# Example usage and testing
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Medical Transcription NLP Pipeline')
    parser.add_argument('--input', '-i', 
                       default='../data/sample_transcript.txt',
                       help='Input transcript file')
    parser.add_argument('--output', '-o',
                       default='../results/analysis_results.json',
                       help='Output JSON file')
    parser.add_argument('--no-sentiment', 
                       action='store_true',
                       help='Skip sentiment analysis (faster)')
    parser.add_argument('--no-soap',
                       action='store_true',
                       help='Skip SOAP note generation')
    
    args = parser.parse_args()
    
    # Initialize pipeline
    pipeline = MedicalTranscriptionPipeline(
        use_sentiment=not args.no_sentiment,
        use_soap=not args.no_soap
    )
    
    # Process transcript
    results = pipeline.process_file(args.input, args.output)
    
    
    # Display results
    print("\n" + "=" * 60)
    print("MEDICAL NLP ANALYSIS RESULTS")
    print("=" * 60)
    
    # Safe print function for Windows console
    def safe_print(text):
        """Print with error handling for Unicode issues"""
        try:
            print(text)
        except UnicodeEncodeError:
            # Fallback: encode as ASCII, replace non-ASCII chars
            print(text.encode('ascii', errors='replace').decode('ascii'))
    
    try:
        safe_print("\n[MEDICAL NLP SUMMARY]")
        safe_print("-" * 60)
        safe_print(format_json_output(results['Medical_NLP_Summary']))
        
        if results.get('Sentiment_Analysis'):
            safe_print("\n[SENTIMENT & INTENT ANALYSIS]")
            safe_print("-" * 60)
            # Show overall only (detailed analysis is too verbose)
            overall = {
                "sentiment": results['Sentiment_Analysis']['sentiment'],
                "intent": results['Sentiment_Analysis']['intent']
            }
            safe_print(format_json_output(overall))
        
        if results.get('SOAP_Note'):
            safe_print("\n[SOAP NOTE]")
            safe_print("-" * 60)
            safe_print(format_json_output(results['SOAP_Note']))
    except Exception as e:
        print(f"\nNote: Results were saved successfully, but console display encountered an error: {e}")
        print(f"Please check the output file for full results.")
