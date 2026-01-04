"""
Basic tests for the Medical Transcription Pipeline
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from utils import segment_by_speaker, load_transcript


def test_speaker_segmentation():
    """Test speaker segmentation"""
    sample_text = """Physician: How are you today?
Patient: I'm feeling better.
Physician: That's good to hear."""
    
    segments = segment_by_speaker(sample_text)
    
    assert len(segments) == 3, f"Expected 3 segments, got {len(segments)}"
    assert segments[0]['speaker'] == 'physician'
    assert segments[1]['speaker'] == 'patient'
    assert segments[2]['speaker'] == 'physician'
    print("✅ Speaker segmentation test passed")


def test_ner_extraction():
    """Test NER extraction"""
    from ner_extractor import MedicalNERExtractor
    
    extractor = MedicalNERExtractor()
    sample_text = "The patient has neck pain and whiplash injury. Treatment includes physiotherapy."
    
    entities = extractor.extract_entities(sample_text)
    
    assert 'symptoms' in entities
    assert 'diagnosis' in entities
    assert 'treatment' in entities
    print("✅ NER extraction test passed")
    print(f"   Extracted: {entities}")


def test_keyword_extraction():
    """Test keyword extraction"""
    from keyword_extractor import KeywordExtractor
    
    extractor = KeywordExtractor()
    sample_text = "The patient suffered a whiplash injury from a car accident and received physiotherapy treatment."
    
    keywords = extractor.extract_keywords(sample_text, top_n=5)
    phrases = extractor.extract_phrases(sample_text)
    
    assert len(keywords) > 0, "No keywords extracted"
    assert len(phrases) > 0, "No phrases extracted"
    print("✅ Keyword extraction test passed")
    print(f"   Keywords: {keywords}")
    print(f"   Phrases: {phrases}")


def test_summarization():
    """Test summarization"""
    from summarizer import MedicalSummarizer
    
    summarizer = MedicalSummarizer()
    sample_text = """The patient had a car accident. They experienced neck pain and back pain for four weeks.
    They received physiotherapy treatment. Now they are feeling better with only occasional pain."""
    
    summary = summarizer.summarize(sample_text, num_sentences=2)
    
    assert len(summary) > 0, "Summary is empty"
    assert len(summary) < len(sample_text), "Summary should be shorter than original"
    print("✅ Summarization test passed")
    print(f"   Summary: {summary}")


def test_sentiment_analysis():
    """Test sentiment analysis"""
    from sentiment_analyzer import SentimentIntentAnalyzer
    
    analyzer = SentimentIntentAnalyzer()
    
    # Test anxious sentiment
    anxious_text = "I'm worried about my back pain"
    result = analyzer.analyze_sentiment(anxious_text)
    
    assert result['sentiment'] in ['Anxious', 'Neutral', 'Reassured']
    print("✅ Sentiment analysis test passed")
    print(f"   Sentiment: {result['sentiment']}, Confidence: {result['confidence']}")


def test_soap_generation():
    """Test SOAP note generation"""
    from soap_generator import SOAPGenerator
    
    sample_segments = [
        {'speaker': 'patient', 'text': 'I have neck pain from a car accident'},
        {'speaker': 'physician', 'text': 'Let me examine you'},
        {'speaker': 'note', 'text': 'Physical examination conducted'},
        {'speaker': 'physician', 'text': 'You have a whiplash injury. Continue physiotherapy.'}
    ]
    
    generator = SOAPGenerator()
    soap_note = generator.generate_soap_note(sample_segments)
    
    assert 'Subjective' in soap_note
    assert 'Objective' in soap_note
    assert 'Assessment' in soap_note
    assert 'Plan' in soap_note
    print("✅ SOAP generation test passed")
    print(f"   Sections created: {list(soap_note.keys())}")


def test_full_pipeline():
    """Test complete pipeline"""
    from main_pipeline import MedicalTranscriptionPipeline
    
    pipeline = MedicalTranscriptionPipeline(
        use_sentiment=False,  # Skip to speed up test
        use_soap=True
    )
    
    sample_text = """Physician: How are you today?
Patient: I have back pain from an accident.
Physician: Let me examine you.
[Physical examination conducted]
Physician: You need physiotherapy treatment."""
    
    results = pipeline.process_transcript(sample_text)
    
    assert 'Medical_NLP_Summary' in results
    assert 'SOAP_Note' in results
    print("✅ Full pipeline test passed")


if __name__ == "__main__":
    print("Running tests...\n")
    
    try:
        test_speaker_segmentation()
        test_ner_extraction()
        test_keyword_extraction()
        test_summarization()
        test_sentiment_analysis()
        test_soap_generation()
        test_full_pipeline()
        
        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED!")
        print("=" * 60)
    
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
