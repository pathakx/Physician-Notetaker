#!/usr/bin/env python3
"""
Physician Notetaker - Main Entry Point
Run this from the project root directory
"""

import sys
import os

# Add src directory to Python path
src_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
sys.path.insert(0, src_path)

# Change to src directory for relative path compatibility
original_dir = os.getcwd()
os.chdir(src_path)

try:
    # Import and run the main pipeline
    from main_pipeline import MedicalTranscriptionPipeline
    from utils import format_json_output
    import argparse
    
    def main():
        """Main entry point for the pipeline"""
        parser = argparse.ArgumentParser(
            description='Medical Transcription NLP Pipeline',
            epilog='Example: python main.py --input data/sample_transcript.txt --output results/output.json'
        )
        
        parser.add_argument(
            '--input', '-i',
            default='data/sample_transcript.txt',
            help='Input transcript file (default: data/sample_transcript.txt)'
        )
        
        parser.add_argument(
            '--output', '-o',
            default='results/analysis_results.json',
            help='Output JSON file (default: results/analysis_results.json)'
        )
        
        parser.add_argument(
            '--no-sentiment',
            action='store_true',
            help='Skip sentiment analysis (faster execution, ~70%% time saved)'
        )
        
        parser.add_argument(
            '--no-soap',
            action='store_true',
            help='Skip SOAP note generation'
        )
        
        args = parser.parse_args()
        
        # Convert paths to absolute if they're relative
        input_path = args.input if os.path.isabs(args.input) else os.path.join(original_dir, args.input)
        output_path = args.output if os.path.isabs(args.output) else os.path.join(original_dir, args.output)
        
        # Ensure output directory exists
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)
            print(f"Created output directory: {output_dir}")
        
        # Initialize pipeline
        print("=" * 60)
        print("   PHYSICIAN NOTETAKER - Medical Transcription Pipeline")
        print("=" * 60)
        
        pipeline = MedicalTranscriptionPipeline(
            use_sentiment=not args.no_sentiment,
            use_soap=not args.no_soap
        )
        
        # Process transcript
        print(f"\nInput file: {input_path}")
        print(f"Output file: {output_path}\n")
        
        results = pipeline.process_file(input_path, output_path)
        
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
                print(text.encode('ascii', errors='replace').decode('ascii'))
        
        try:
            safe_print("\n[MEDICAL NLP SUMMARY]")
            safe_print("-" * 60)
            safe_print(format_json_output(results['Medical_NLP_Summary']))
            
            if results.get('Sentiment_Analysis'):
                safe_print("\n[SENTIMENT & INTENT ANALYSIS]")
                safe_print("-" * 60)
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
            print(f"\nNote: Results were saved successfully to {output_path}")
            print(f"Console display encountered an error: {e}")
            print(f"Please check the output file for full results.")
        
        print("\n" + "=" * 60)
        print("✓ Processing Complete!")
        print("=" * 60)
        print(f"\nResults saved to: {output_path}")
        print("\nTip: Use --no-sentiment for faster processing")
        print("     python main.py --no-sentiment\n")
        
        return results
    
    if __name__ == "__main__":
        main()
        
finally:
    # Restore original directory
    os.chdir(original_dir)
