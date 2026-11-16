"""
Better template engine that mimics the original review style more closely
"""

import random
from typing import List, Optional, Dict, Any
from .models import ProductInfo, Rating
from .persona import RickyPersonna


class BetterTemplateEngine:
    """
    Improved template engine that generates reviews closer to the original style
    """
    
    def __init__(self):
        self.persona = RickyPersonna()
    
    def generate_review_text(
        self,
        product: ProductInfo,
        rating: Rating,
        notes: Optional[str] = None,
    ) -> str:
        """
        Generate review text that mimics the original style
        """
        # Clean product name
        product_name = self._clean_product_name(product.name)
        
        # Determine if we have a findings/description to use
        has_findings = product.description and len(product.description) > 0
        
        # Build the review based on rating
        if rating == Rating.FIVE:
            review = self._generate_five_star_review(product_name, product, has_findings)
        else:
            review = self._generate_four_star_review(product_name, product, has_findings)
        
        # Clean up
        review = review.replace("  ", " ")
        review = review.strip()
        
        # Capitalize first letter
        if review:
            review = review[0].upper() + review[1:]
        
        return review
    
    def _clean_product_name(self, name: str) -> str:
        """Clean product name for use in sentences"""
        if not name:
            return "it"
        
        # Remove special characters
        name = name.replace("\u2109", "").replace("\u2103", "").replace("\u00b0", "")
        name = name.replace("™", "").replace("®", "")
        
        # Get the main noun phrase
        # Remove leading numbers and special characters
        parts = name.split()
        if parts and parts[0][0].isdigit():
            parts = parts[1:]
        
        # Take first 2-3 words
        if len(parts) > 3:
            name = " ".join(parts[:3])
        
        return name
    
    def _generate_five_star_review(
        self,
        product_name: str,
        product: ProductInfo,
        has_findings: bool,
    ) -> str:
        """Generate a 5-star review"""
        
        # Choose a review structure
        structure = random.choice([
            "context_then_details",
            "details_then_experience",
            "experience_then_conclusion",
            "comparison_then_praise",
        ])
        
        if structure == "context_then_details":
            return self._structure_context_then_details(product_name, product, has_findings)
        
        elif structure == "details_then_experience":
            return self._structure_details_then_experience(product_name, product, has_findings)
        
        elif structure == "experience_then_conclusion":
            return self._structure_experience_then_conclusion(product_name, product, has_findings)
        
        else:
            return self._structure_comparison_then_praise(product_name, product, has_findings)
    
    def _generate_four_star_review(
        self,
        product_name: str,
        product: ProductInfo,
        has_findings: bool,
    ) -> str:
        """Generate a 4-star review with a limitation"""
        
        # Start with a 5-star review
        base = self._generate_five_star_review(product_name, product, has_findings)
        
        # Add a limitation
        limitation = self._generate_limitation_sentence(product_name, product)
        
        # Insert the limitation at a natural point
        sentences = [s.strip() for s in base.split(". ") if s.strip()]
        
        if len(sentences) > 2:
            # Insert after the second sentence
            insert_pos = 2
        else:
            insert_pos = len(sentences)
        
        sentences.insert(insert_pos, limitation)
        
        return ". ".join(sentences) + "."
    
    def _structure_context_then_details(
        self,
        product_name: str,
        product: ProductInfo,
        has_findings: bool,
    ) -> str:
        """Structure: Context sentence, then details, then conclusion"""
        
        # Context
        context = self._generate_context_sentence(product_name, product)
        
        # Details
        if has_findings and product.description:
            details = self._make_first_person(product.description)
        else:
            details = self._generate_detail_sentence(product_name, product)
        
        # More details
        details2 = self._generate_detail_sentence2(product_name, product)
        
        # Conclusion
        conclusion = self._generate_conclusion_sentence(product_name, product)
        
        return f"{context}. {details}. {details2}. {conclusion}."
    
    def _structure_details_then_experience(
        self,
        product_name: str,
        product: ProductInfo,
        has_findings: bool,
    ) -> str:
        """Structure: Details first, then personal experience"""
        
        # Details
        if has_findings and product.description:
            details = self._make_first_person(product.description)
        else:
            details = self._generate_detail_sentence(product_name, product)
        
        # Experience
        experience = self._generate_experience_sentence(product_name, product)
        
        # More experience
        experience2 = self._generate_experience_sentence2(product_name, product)
        
        # Conclusion
        conclusion = self._generate_conclusion_sentence(product_name, product)
        
        return f"{details}. {experience}. {experience2}. {conclusion}."
    
    def _structure_experience_then_conclusion(
        self,
        product_name: str,
        product: ProductInfo,
        has_findings: bool,
    ) -> str:
        """Structure: Personal experience first, then conclusion"""
        
        # Experience
        experience = self._generate_experience_sentence(product_name, product)
        
        # Details
        if has_findings and product.description:
            details = self._make_first_person(product.description)
        else:
            details = self._generate_detail_sentence(product_name, product)
        
        # More details
        details2 = self._generate_detail_sentence2(product_name, product)
        
        # Conclusion
        conclusion = self._generate_conclusion_sentence(product_name, product)
        
        return f"{experience}. {details}. {details2}. {conclusion}."
    
    def _structure_comparison_then_praise(
        self,
        product_name: str,
        product: ProductInfo,
        has_findings: bool,
    ) -> str:
        """Structure: Comparison to alternatives, then praise"""
        
        # Comparison
        comparison = self._generate_comparison_sentence(product_name, product)
        
        # Details
        if has_findings and product.description:
            details = self._make_first_person(product.description)
        else:
            details = self._generate_detail_sentence(product_name, product)
        
        # Experience
        experience = self._generate_experience_sentence(product_name, product)
        
        # Conclusion
        conclusion = self._generate_conclusion_sentence(product_name, product)
        
        return f"{comparison}. {details}. {experience}. {conclusion}."
    
    def _make_first_person(self, text: str) -> str:
        """Convert text to first person if it isn't already"""
        if any(word in text.lower() for word in ['i ', 'my ', 'we ', 'i\'m']):
            return text
        
        # Try to make it first person
        text_lower = text.lower()
        
        if text_lower.startswith("the "):
            return f"I like that {text_lower[4:]}"
        elif text_lower.startswith("this "):
            return f"I found that {text_lower}"
        elif text_lower.startswith("it "):
            return f"I appreciate that {text_lower}"
        else:
            return f"I found that {text_lower}"
    
    def _generate_context_sentence(self, product_name: str, product: ProductInfo) -> str:
        """Generate a context sentence - always first person"""
        category = product.category or "general"
        
        templates = {
            "electronics": [
                f"I solder a good bit, and {product_name} is one of those things you don't think about until you need it",
                f"I have {product_name} on my workbench, and it has become essential",
                f"I do electronics work regularly, and I reach for {product_name} often",
                f"I do a fair amount of soldering, and {product_name} makes it easier",
                f"I work with circuits a lot, and {product_name} is always handy",
            ],
            "tools": [
                f"I use {product_name} in the workshop, and it has earned its spot",
                f"I work on projects regularly, and {product_name} is what I use",
                f"I keep {product_name} handy in my toolbox for when I need it",
                f"When I need to do {category} work, {product_name} is my go-to",
                f"I have several tools, but {product_name} gets used the most",
            ],
            "automotive": [
                f"I have {product_name} in my truck, and it has proven reliable",
                f"I do automotive work, and {product_name} does the job well",
                f"I installed {product_name} on my vehicle, and it works great",
                f"When I'm working on cars, {product_name} is what I reach for",
                f"I maintain my own vehicles, and {product_name} is essential",
            ],
            "home": [
                f"I have {product_name} around the house, and it has been useful",
                f"I use {product_name} for home projects, and it fits the bill",
                f"I put {product_name} to use in the house, and it works well",
                f"When I needed something for {category}, {product_name} was the answer",
                f"I like to keep things organized, and {product_name} helps",
            ],
            "medical": [
                f"I keep {product_name} on hand for first aid",
                f"I have {product_name} in my medicine cabinet, and it's a good choice",
                f"When someone in my family gets hurt, {product_name} is what we use",
                f"I maintain a well-stocked first aid kit, and {product_name} has its place",
                f"I believe in being prepared, and {product_name} is part of that",
            ],
        }
        
        if category in templates:
            return random.choice(templates[category])
        else:
            return random.choice([
                f"I use {product_name} for {category} work",
                f"I have {product_name} for when I need it for {category}",
                f"I picked up {product_name} to use for {category}",
            ])
    
    def _generate_detail_sentence(self, product_name: str, product: ProductInfo) -> str:
        """Generate a detail sentence - use first person when possible"""
        if product.features:
            feature = random.choice(product.features)
            return f"I like that the {feature} works as expected"
        
        templates = [
            f"I found {product_name} to be well constructed and durable",
            f"I can see that the build quality on {product_name} is solid",
            f"I appreciate that {product_name} does what it says it will do",
            f"I like that it's built to last, which is what you want",
            f"I notice that {product_name} is made with good materials",
        ]
        return random.choice(templates)
    
    def _generate_detail_sentence2(self, product_name: str, product: ProductInfo) -> str:
        """Generate a second detail sentence"""
        templates = [
            f"It handles the job without any drama",
            f"I haven't had any issues with {product_name} so far",
            f"It performs consistently under normal use",
            f"The materials are good quality",
            f"It's designed right for the purpose",
            f"I like how it works without any fuss",
        ]
        return random.choice(templates)
    
    def _generate_experience_sentence(self, product_name: str, product: ProductInfo) -> str:
        """Generate an experience sentence"""
        category = product.category or "general"
        
        templates = {
            "electronics": [
                f"I used {product_name} on a recent project, and it performed well",
                f"On the bench, {product_name} has held up through regular use",
                f"I've put {product_name} through its paces, and it works as expected",
                f"Testing {product_name} showed it meets the specifications",
                f"I tried {product_name} out, and it did exactly what I needed",
            ],
            "tools": [
                f"I've used {product_name} on several jobs, and it hasn't let me down",
                f"In the shop, {product_name} gets regular use",
                f"I put {product_name} to work, and it handled the task",
                f"{product_name} has become a regular part of my toolkit",
                f"I reach for {product_name} often, and it always delivers",
            ],
            "automotive": [
                f"I installed {product_name} on my truck, and it's been working great",
                f"On the road, {product_name} has proven reliable",
                f"I've used {product_name} for automotive work, and it does the job",
                f"{product_name} fits well and works as it should",
                f"I put {product_name} on my vehicle, and it's been solid",
            ],
            "home": [
                f"I've had {product_name} in use around the house, and it's working well",
                f"In daily use, {product_name} has held up",
                f"I put {product_name} to use, and it solved the problem",
                f"{product_name} has been a good addition to the home",
                f"I use {product_name} regularly, and it's been reliable",
            ],
        }
        
        if category in templates:
            return random.choice(templates[category])
        else:
            return random.choice([
                f"I've used {product_name} regularly, and it works well",
                f"{product_name} has been in use, and it's reliable",
                f"I put {product_name} to the test, and it passed",
                f"I tried {product_name}, and it performed as expected",
            ])
    
    def _generate_experience_sentence2(self, product_name: str, product: ProductInfo) -> str:
        """Generate a second experience sentence"""
        templates = [
            f"It's done everything I've asked of it",
            f"I haven't had any complaints with {product_name} so far",
            f"It's worked well in all the situations I've used it",
            f"I haven't had any issues with it",
            f"It's performed consistently",
            f"It's been reliable through regular use",
        ]
        return random.choice(templates)
    
    def _generate_comparison_sentence(self, product_name: str, product: ProductInfo) -> str:
        """Generate a comparison sentence"""
        templates = [
            f"Unlike the cheap version I had before, {product_name} is built to last",
            f"Compared to similar products, {product_name} stands out",
            f"Where other products failed, {product_name} delivered",
            f"Not like the last one I bought, which had issues",
            f"This is better than the generic version in several ways",
            f"I've tried others, but {product_name} is the best so far",
        ]
        return random.choice(templates)
    
    def _generate_conclusion_sentence(self, product_name: str, product: ProductInfo) -> str:
        """Generate a conclusion sentence"""
        templates = [
            f"Does what it says, no drama",
            f"Good product, worth the price",
            f"Does its one job right",
            f"Hard to argue with that",
            f"Would buy again",
            f"Recommended",
            f"It earns its keep",
            f"A solid choice",
            f"I'm happy with it",
            f"No complaints",
        ]
        return random.choice(templates)
    
    def _generate_limitation_sentence(self, product_name: str, product: ProductInfo) -> str:
        """Generate a limitation sentence for 4-star reviews"""
        if product.category:
            category = product.category.lower()
            
            if "electronics" in category:
                limitations = [
                    f"Four stars because it could use a bit more shielding",
                    f"The only downside is the connectors could be more robust",
                    f"Not perfect, but it works well for most applications",
                    f"I'd give it five stars if it had a bit better protection",
                ]
            elif "tools" in category:
                limitations = [
                    f"Four stars because the handle could be more comfortable",
                    f"The only issue is it's a bit heavier than I'd like",
                    f"Not quite perfect, but it does the job well",
                    f"I'd rate it higher if it was a bit lighter",
                ]
            elif "automotive" in category:
                limitations = [
                    f"Four stars because the mount could be more secure",
                    f"The only downside is it doesn't fit all vehicles",
                    f"Not perfect, but it works for my truck",
                    f"I'd give it five stars if the fit was a bit better",
                ]
            elif "home" in category:
                limitations = [
                    f"Four stars because it could be a bit more durable",
                    f"The only issue is it doesn't match my decor perfectly",
                    f"Not perfect, but it works well for the price",
                    f"I'd rate it higher if it was a bit larger",
                ]
            else:
                limitations = [
                    f"Four stars because it could be improved in one area",
                    f"The only downside is a minor issue",
                    f"Not perfect, but still a good product",
                    f"I'd give it five stars if not for one small thing",
                ]
        else:
            limitations = [
                f"Four stars because it could be better",
                f"The only downside is a small issue",
                f"Not perfect, but still worth it",
                f"I'd rate it higher if it was just a bit better",
            ]
        
        return random.choice(limitations)
