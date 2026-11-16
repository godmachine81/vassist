#!/usr/bin/env python3
"""
Test script for Vine Reviewer System
Runs the user's 133 vine reviews through the system for validation and testing
"""

import sys
from pathlib import Path
from typing import List, Dict, Any
import json

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from vine_reviewer.core import VineReviewer, ReviewConfig
from vine_reviewer.models import ProductInfo, Review, Rating
from vine_reviewer.persona import RickyPersonna


def load_original_reviews(filepath: str) -> List[Dict[str, Any]]:
    """Load the original 133 reviews from the markdown file"""
    content = Path(filepath).read_text(encoding="utf-8")
    
    reviews = []
    current_review = {}
    in_review = False
    
    lines = content.split("\n")
    for line in lines:
        line = line.strip()
        
        # Skip empty lines
        if not line:
            if current_review:
                reviews.append(current_review)
                current_review = {}
            continue
        
        # Check for review number (e.g., "1.", "2.")
        if line[0].isdigit() and line[1] == ".":
            if current_review:
                reviews.append(current_review)
                current_review = {}
            
            # Parse review number and title
            parts = line[2:].split(" ", 1)
            if len(parts) >= 1:
                current_review["number"] = int(line.split(".")[0])
                current_review["title"] = parts[0] if parts[0] else ""
                if len(parts) > 1:
                    current_review["title"] += " " + parts[1]
            in_review = True
        
        # Check for Findings
        elif line.startswith("Findings:"):
            current_review["findings"] = line.split(":", 1)[1].strip()
        
        # Check for Rating
        elif line.startswith("Rating:"):
            rating_str = line.split(":", 1)[1].strip()
            current_review["rating"] = int(rating_str.split("/")[0])
        
        # Review text (everything else)
        elif in_review and "Findings:" not in line and "Rating:" not in line:
            if "text" not in current_review:
                current_review["text"] = line
            else:
                current_review["text"] += " " + line
    
    # Add the last review
    if current_review:
        reviews.append(current_review)
    
    return reviews


def analyze_original_reviews(reviews: List[Dict]) -> Dict[str, Any]:
    """Analyze the original reviews"""
    analysis = {
        "total": len(reviews),
        "ratings": {"5": 0, "4": 0, "3": 0, "2": 0, "1": 0},
        "avg_rating": 0,
        "length_stats": {"min": float('inf'), "max": 0, "total": 0},
        "categories": {},
        "voice_consistency": {
            "first_person_count": 0,
            "hyphenated_compounds": 0,
            "catch_phrase_usage": {},
        },
    }
    
    persona = RickyPersonna()
    
    for review in reviews:
        # Rating analysis
        rating = review.get("rating", 5)
        analysis["ratings"][str(rating)] += 1
        
        # Length analysis
        text = review.get("text", "")
        length = len(text.split())
        analysis["length_stats"]["min"] = min(analysis["length_stats"]["min"], length)
        analysis["length_stats"]["max"] = max(analysis["length_stats"]["max"], length)
        analysis["length_stats"]["total"] += length
        
        # Voice consistency
        if "I " in text or "my " in text or "we " in text:
            analysis["voice_consistency"]["first_person_count"] += 1
        
        # Check for hyphenated compounds
        for compound in persona.AVOID_HYPHENATED:
            if compound in text:
                analysis["voice_consistency"]["hyphenated_compounds"] += 1
        
        # Check for catch phrases
        for phrase in persona.CATCH_PHRASES:
            if phrase in text.lower():
                analysis["voice_consistency"]["catch_phrase_usage"][phrase] = \
                    analysis["voice_consistency"]["catch_phrase_usage"].get(phrase, 0) + 1
        
        # Category detection (simple)
        title = review.get("title", "").lower()
        for word in title.split():
            if word in ["electronics", "rf", "antenna", "cable", "radio", "scanner"]:
                category = "Electronics/RF"
            elif word in ["tool", "clamp", "mount", "bracket", "hardware"]:
                category = "Tools/Hardware"
            elif word in ["car", "automotive", "vehicle", "truck"]:
                category = "Automotive"
            elif word in ["home", "kitchen", "bathroom", "house"]:
                category = "Home"
            elif word in ["outdoor", "hunting", "fishing", "trail", "field"]:
                category = "Outdoor"
            else:
                continue
            
            analysis["categories"][category] = analysis["categories"].get(category, 0) + 1
            break
    
    # Calculate averages
    if analysis["total"] > 0:
        analysis["avg_rating"] = sum(
            int(r) * count for r, count in analysis["ratings"].items()
        ) / analysis["total"]
        analysis["length_stats"]["avg"] = \
            analysis["length_stats"]["total"] / analysis["total"]
    
    return analysis


def test_system_on_sample(reviews: List[Dict], sample_size: int = 10) -> Dict[str, Any]:
    """Test the Vine Reviewer system on a sample of reviews"""
    reviewer = VineReviewer()
    
    results = {
        "sample_size": sample_size,
        "generated_reviews": [],
        "validation_results": [],
        "comparisons": [],
    }
    
    # Select sample reviews
    sample_reviews = reviews[:sample_size]
    
    for i, original in enumerate(sample_reviews):
        # Create product info from original
        product = ProductInfo(
            name=original.get("title", f"Product {i+1}"),
            category=original.get("category", "general"),
        )
        
        # Generate new review
        generated = reviewer.create_review(product)
        results["generated_reviews"].append(generated.to_dict())
        
        # Validate generated review
        validation = reviewer.validate_review(generated)
        results["validation_results"].append({
            "review_id": i+1,
            "validation": validation,
        })
        
        # Compare with original
        comparison = {
            "original_rating": original.get("rating", 5),
            "generated_rating": generated.rating.value,
            "original_length": len(original.get("text", "").split()),
            "generated_length": len(generated.text.split()),
        }
        results["comparisons"].append(comparison)
    
    return results


def generate_new_reviews_from_originals(
    original_reviews: List[Dict],
    count: int = 5,
) -> List[Review]:
    """Generate new reviews using product info from originals"""
    reviewer = VineReviewer()
    
    new_reviews = []
    
    for i, original in enumerate(original_reviews[:count]):
        product = ProductInfo(
            name=original.get("title", f"Product {i+1}"),
            description=original.get("findings", ""),
            category=original.get("category", "general"),
        )
        
        review = reviewer.create_review(product)
        new_reviews.append(review)
    
    return new_reviews


def main():
    """Main test function"""
    print("=" * 80)
    print("VINE REVIEWER SYSTEM - TESTING ON 133 REVIEWS")
    print("=" * 80)
    print()
    
    # Load original reviews
    original_file = "/mnt/vibefs/uploads/ad3fba78-d04e-4dad-8ac9-bae16c07fe91/hrUAiTwP-vine-reviews-fixed-batch-133.md"
    
    if not Path(original_file).exists():
        print(f"ERROR: Original review file not found at {original_file}")
        return
    
    print("Loading original reviews...")
    original_reviews = load_original_reviews(original_file)
    print(f"✓ Loaded {len(original_reviews)} reviews")
    print()
    
    # Analyze original reviews
    print("Analyzing original reviews...")
    analysis = analyze_original_reviews(original_reviews)
    
    print("\n" + "=" * 80)
    print("ORIGINAL REVIEW ANALYSIS")
    print("=" * 80)
    
    print(f"\nTotal Reviews: {analysis['total']}")
    print(f"Average Rating: {analysis['avg_rating']:.2f}/5")
    print(f"Rating Distribution:")
    for rating, count in sorted(analysis['ratings'].items()):
        if count > 0:
            print(f"  {rating}/5: {count} ({count/analysis['total']*100:.1f}%)")
    
    print(f"\nLength Statistics:")
    print(f"  Min: {analysis['length_stats']['min']} words")
    print(f"  Max: {analysis['length_stats']['max']} words")
    print(f"  Avg: {analysis['length_stats']['avg']:.1f} words")
    
    print(f"\nCategory Distribution:")
    for category, count in sorted(analysis['categories'].items(), key=lambda x: x[1], reverse=True):
        print(f"  {category}: {count} ({count/analysis['total']*100:.1f}%)")
    
    print(f"\nVoice Consistency:")
    print(f"  First-person usage: {analysis['voice_consistency']['first_person_count']}/{analysis['total']} ({analysis['voice_consistency']['first_person_count']/analysis['total']*100:.1f}%)")
    print(f"  Hyphenated compounds: {analysis['voice_consistency']['hyphenated_compounds']}")
    
    if analysis['voice_consistency']['catch_phrase_usage']:
        print(f"  Catch phrase usage:")
        for phrase, count in sorted(
            analysis['voice_consistency']['catch_phrase_usage'].items(),
            key=lambda x: x[1],
            reverse=True,
        ):
            print(f"    '{phrase}': {count}")
    
    # Test system on sample
    print("\n" + "=" * 80)
    print("TESTING VINE REVIEWER SYSTEM")
    print("=" * 80)
    
    print("\nGenerating new reviews from sample products...")
    sample_size = min(10, len(original_reviews))
    test_results = test_system_on_sample(original_reviews, sample_size)
    
    print(f"\n✓ Generated {len(test_results['generated_reviews'])} test reviews")
    
    # Show validation results
    print("\nValidation Results:")
    valid_count = sum(
        1 for v in test_results['validation_results'] 
        if v['validation']['valid']
    )
    print(f"  Valid: {valid_count}/{sample_size} ({valid_count/sample_size*100:.1f}%)")
    
    avg_score = sum(
        v['validation']['score'] for v in test_results['validation_results']
    ) / sample_size
    print(f"  Average Score: {avg_score:.1f}/100")
    
    # Show comparison
    print("\nComparison with Originals:")
    matching_ratings = sum(
        1 for c in test_results['comparisons']
        if c['original_rating'] == c['generated_rating']
    )
    print(f"  Rating match: {matching_ratings}/{sample_size} ({matching_ratings/sample_size*100:.1f}%)")
    
    # Generate sample output
    print("\n" + "=" * 80)
    print("SAMPLE GENERATED REVIEWS")
    print("=" * 80)
    
    # Generate 3 sample reviews
    sample_reviews = generate_new_reviews_from_originals(original_reviews, 3)
    
    for i, review in enumerate(sample_reviews, 1):
        print(f"\n--- Generated Review {i} ---")
        print(review.to_amazon_format())
        
        # Validate
        validation = RickyPersonna().validate_review(review.text)
        print(f"\nValidation: {validation['score']}/100")
        if not validation['valid']:
            print("Issues:", validation['issues'])
    
    # Save test results
    print("\n" + "=" * 80)
    print("SAVING TEST RESULTS")
    print("=" * 80)
    
    output_dir = Path("/workspace/vine_review_system/test_results")
    output_dir.mkdir(exist_ok=True)
    
    # Save analysis
    analysis_file = output_dir / "original_analysis.json"
    with open(analysis_file, 'w', encoding='utf-8') as f:
        json.dump(analysis, f, indent=2)
    print(f"✓ Original analysis saved to {analysis_file}")
    
    # Save test results
    test_file = output_dir / "test_results.json"
    with open(test_file, 'w', encoding='utf-8') as f:
        json.dump(test_results, f, indent=2, default=str)
    print(f"✓ Test results saved to {test_file}")
    
    # Save generated samples
    samples_file = output_dir / "generated_samples.md"
    with open(samples_file, 'w', encoding='utf-8') as f:
        f.write("# Generated Sample Reviews\n\n")
        for i, review in enumerate(sample_reviews, 1):
            f.write(f"## Sample {i}\n\n")
            f.write(review.to_markdown())
            f.write("\n")
    print(f"✓ Generated samples saved to {samples_file}")
    
    # Create a batch file
    batch = VineReviewer().process_batch(
        [ProductInfo(name=o.get("title", ""), description=o.get("findings", "")) 
         for o in original_reviews[:20]],
        "Test Batch - First 20 Products"
    )
    
    batch_file = output_dir / "test_batch.md"
    with open(batch_file, 'w', encoding='utf-8') as f:
        f.write(batch.to_markdown())
    print(f"✓ Test batch saved to {batch_file}")
    
    print("\n" + "=" * 80)
    print("TEST COMPLETE")
    print("=" * 80)
    print("\nAll test results have been saved to /workspace/vine_review_system/test_results/")
    print("\nThe Vine Reviewer System is ready to use!")
    print("\nTo use the system:")
    print("  1. Install dependencies: pip install -r requirements.txt")
    print("  2. Run CLI: python -m vine_reviewer.cli")
    print("  3. Or use programmatically: from vine_reviewer import VineReviewer")


if __name__ == "__main__":
    main()
