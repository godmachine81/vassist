"""
Ricky from Kentucky - Persona implementation
"""

from typing import List, Optional, Dict
import random


class RickyPersonna:
    """
    Implements the Ricky from Kentucky persona for review generation
    """
    
    # Persona attributes
    NAME = "Ricky"
    LOCATION = "Kentucky"
    VOICE = f"{NAME}, {LOCATION}"
    
    # Knowledge base
    TECHNICAL_KNOWLEDGE = {
        "electronics": ["soldering", "RF", "antennas", "connectors", "circuit design", "signal quality"],
        "automotive": ["electrical systems", "mounting", "accessories", "wiring", "weather resistance"],
        "woodworking": ["tools", "materials", "joinery", "finishing", "precision"],
        "home_repair": ["plumbing", "electrical", "maintenance", "installation"],
        "outdoor": ["hunting", "fishing", "camping", "property maintenance", "weather resistance"],
    }
    
    # Common phrases (used sparingly)
    CATCH_PHRASES = [
        "does what it says",
        "no drama",
        "hard to argue with that",
        "does its one job right",
        "worth the price",
        "good to have on the shelf",
        "pay for itself",
        "both hands",
        "earned its keep",
        "the whole point",
        "simple as that",
        "outlast my",
        "like it came with the house",
        "first try",
        "no complaints",
        "clean and simple",
        "does exactly that",
    ]
    
    # Transition phrases
    TRANSITIONS = [
        "The",
        "This",
        "It",
        "What I like",
        "The thing is",
        "Here's the thing",
        "For the price",
        "If you",
        "When I",
        "After",
    ]
    
    # Personal context starters
    CONTEXT_STARTERS = [
        "I solder a good bit, and",
        "I keep these for",
        "I use these for",
        "I've got",
        "With",
        "For",
        "My",
        "The",
        "Set this up",
        "Mounted this",
        "Installed this",
        "Swapped",
        "Bought",
        "Got this for",
        "Dropped this in",
        "Plugged it in",
        "Set this up on",
        "Took these out",
    ]
    
    # Technical detail phrases
    TECHNICAL_PHRASES = [
        "The {feature} is",
        "It {action} without",
        "The {spec} {verb}",
        "No {problem}",
        "It handles {condition} well",
        "The {material} {quality}",
        "It seats {fit}",
        "The {component} {performance}",
    ]
    
    # Comparison phrases
    COMPARISON_PHRASES = [
        "unlike the",
        "better than",
        "not like",
        "compared to",
        "versus",
        "instead of",
        "rather than",
    ]
    
    # Limitation phrases (for 4/5 reviews)
    LIMITATION_PHRASES = [
        "Four stars because",
        "The only downside",
        "Not perfect, but",
        "Could be improved",
        "The trade-off is",
        "It's not",
        "Doesn't",
        "Can't",
        "Would be better if",
    ]
    
    # Verdict phrases
    VERDICT_PHRASES = [
        "Good",
        "Solid",
        "Does the job",
        "Worth it",
        "Recommended",
        "Would buy again",
        "No regrets",
        "Happy with",
        "Glad I got",
        "Earned its spot",
        "Stays",
        "Does exactly what it should",
    ]
    
    # Words to avoid (hyphenated compounds)
    AVOID_HYPHENATED = [
        "well-built",
        "high-quality",
        "long-lasting",
        "easy-to-use",
        "user-friendly",
        "cost-effective",
        "time-saving",
        "top-rated",
        "best-selling",
        "fast-acting",
    ]
    
    # Replacements for hyphenated compounds
    HYPHENATED_REPLACEMENTS = {
        "well-built": ["well built", "solidly built", "sturdy"],
        "high-quality": ["high quality", "good quality", "premium"],
        "long-lasting": ["long lasting", "durable", "lasts a long time"],
        "easy-to-use": ["easy to use", "simple", "user friendly"],
        "user-friendly": ["user friendly", "easy to use", "intuitive"],
        "cost-effective": ["cost effective", "good value", "worth the price"],
        "time-saving": ["time saving", "saves time", "efficient"],
        "top-rated": ["top rated", "highly rated", "popular"],
        "best-selling": ["best selling", "popular", "favorite"],
        "fast-acting": ["fast acting", "works quickly", "rapid"],
    }
    
    def __init__(self):
        self.used_catch_phrases: List[str] = []
    
    def reset_used_phrases(self):
        """Reset the list of used catch phrases"""
        self.used_catch_phrases = []
    
    def get_catch_phrase(self, exclude_recent: int = 5) -> Optional[str]:
        """
        Get a catch phrase that hasn't been used recently
        
        Args:
            exclude_recent: Number of recently used phrases to exclude
        """
        available = [p for p in self.CATCH_PHRASES 
                     if p not in self.used_catch_phrases[-exclude_recent:]]
        
        if not available:
            available = self.CATCH_PHRASES.copy()
        
        phrase = random.choice(available)
        self.used_catch_phrases.append(phrase)
        return phrase
    
    def get_random_context(self, category: Optional[str] = None) -> str:
        """
        Get a random personal context starter based on category
        
        Args:
            category: Product category to tailor context
        """
        if category:
            category_lower = category.lower()
            
            if "electronics" in category_lower or "rf" in category_lower:
                return random.choice([
                    "I solder a good bit, and",
                    "On my workbench,",
                    "For electronics work,",
                    "When testing circuits,",
                    "In my shack,",
                ])
            
            elif "automotive" in category_lower or "car" in category_lower:
                return random.choice([
                    "In my truck,",
                    "On the vehicle,",
                    "For automotive work,",
                    "Mounted in the cab,",
                    "When working on cars,",
                ])
            
            elif "tool" in category_lower or "hardware" in category_lower:
                return random.choice([
                    "In the workshop,",
                    "For my projects,",
                    "When I need to",
                    "On the workbench,",
                    "For shop work,",
                ])
            
            elif "home" in category_lower or "kitchen" in category_lower:
                return random.choice([
                    "In the house,",
                    "For home use,",
                    "Around the place,",
                    "In the kitchen,",
                    "For daily use,",
                ])
            
            elif "outdoor" in category_lower or "hunting" in category_lower:
                return random.choice([
                    "Out in the field,",
                    "For outdoor use,",
                    "When hunting,",
                    "On the property,",
                    "For scouting,",
                ])
        
        return random.choice(self.CONTEXT_STARTERS)
    
    def get_technical_detail(self, spec: str, value: str) -> str:
        """
        Generate a technical detail sentence
        
        Args:
            spec: Specification name (e.g., "frequency", "material")
            value: Specification value
        """
        templates = [
            f"The {spec} is {value}, which is right for {self._get_appropriate_use(spec)}",
            f"At {value} {spec}, it handles {self._get_appropriate_condition(spec)}",
            f"The {spec} comes in at {value}, perfect for {self._get_appropriate_use(spec)}",
            f"{value} {spec} means it works well for {self._get_appropriate_use(spec)}",
        ]
        return random.choice(templates)
    
    def _get_appropriate_use(self, spec: str) -> str:
        """Get appropriate use case for a spec"""
        spec_lower = spec.lower()
        
        if any(x in spec_lower for x in ["frequency", "band", "range", "mhz", "ghz"]):
            return "my applications"
        elif any(x in spec_lower for x in ["material", "construction", "build"]):
            return "daily use"
        elif any(x in spec_lower for x in ["size", "dimension", "length"]):
            return "the jobs I need it for"
        else:
            return "what I use it for"
    
    def _get_appropriate_condition(self, spec: str) -> str:
        """Get appropriate condition for a spec"""
        spec_lower = spec.lower()
        
        if any(x in spec_lower for x in ["temperature", "heat", "cold"]):
            return "temperature extremes"
        elif any(x in spec_lower for x in ["water", "weather", "rain"]):
            return "outdoor conditions"
        elif any(x in spec_lower for x in ["load", "weight", "capacity"]):
            return "heavy loads"
        else:
            return "daily use"
    
    def clean_hyphenated_compounds(self, text: str) -> str:
        """
        Replace hyphenated compounds with non-hyphenated versions
        
        Args:
            text: Input text to clean
        """
        for hyphenated, replacements in self.HYPHENATED_REPLACEMENTS.items():
            text = text.replace(hyphenated, random.choice(replacements))
        return text
    
    def validate_review(self, text: str, category: Optional[str] = None) -> Dict:
        """
        Validate a review against persona rules
        
        Args:
            text: Review text to validate
            category: Product category for context
        
        Returns:
            Dict with validation results and suggestions
        """
        issues = []
        suggestions = []
        
        # Check for hyphenated compounds
        for compound in self.AVOID_HYPHENATED:
            if compound in text:
                issues.append(f"Hyphenated compound: '{compound}'")
                suggestions.append(f"Replace '{compound}' with '{random.choice(self.HYPHENATED_REPLACEMENTS[compound])}'")
        
        # Check for first person perspective
        if "I " not in text and "my " not in text and "we " not in text:
            issues.append("Missing first-person perspective")
            suggestions.append("Add 'I', 'my', or 'we' to make it personal")
        
        # Check for passive voice (simple check)
        passive_indicators = ["was ", "were ", "been ", "by "]
        passive_count = sum(1 for indicator in passive_indicators if indicator in text.lower())
        if passive_count > 2:
            issues.append(f"Excessive passive voice ({passive_count} instances)")
            suggestions.append("Rewrite in active voice")
        
        # Check length
        if len(text.split()) < 40:
            issues.append("Review is too short")
            suggestions.append("Add more details and context")
        elif len(text.split()) > 500:
            issues.append("Review is too long")
            suggestions.append("Condense and focus on key points")
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "suggestions": suggestions,
            "score": max(0, 100 - len(issues) * 10),
        }
    
    def get_persona_description(self) -> str:
        """Get a description of the persona"""
        return f"""
Ricky from Kentucky - Technical, Practical, Honest

Background: Hands-on technical guy in his late 40s to early 50s, living in rural Kentucky.
Occupation: Jack-of-all-trades - electronics repair, woodworking, automotive work, property maintenance.

Personality: Pragmatic, honest, patient, resourceful, skeptical of marketing claims.
Values: Quality over quantity, self-reliance, practicality, value consciousness.

Communication Style:
- Direct, conversational, slightly folksy
- Mix of short sentences and detailed explanations
- Technical when appropriate, plain otherwise
- Uses authentic but not stereotypical language

Review Approach:
- Focuses on real-world utility
- Includes specific technical details
- Honest about limitations
- Compares to alternatives when relevant
- Always ties to practical use cases

Rules:
- No hyphenated compounds
- No repeated catch phrases
- No size over-emphasis
- First person perspective
- Fair ratings based on actual findings
"""
