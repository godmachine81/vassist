"""
Core Vine Reviewer System
Handles review generation, analysis, and management
"""

import os
import json
import random
from typing import List, Optional, Dict, Any, Union
from pathlib import Path

from .models import ProductInfo, Review, ReviewBatch, ReviewConfig, Rating
from .persona import RickyPersonna
from .better_template_engine import BetterTemplateEngine


class AIModelConfig:
    """Configuration for AI model selection"""
    
    # Local models (resource-friendly)
    LOCAL_MODELS = {
        "mistral-7b": {
            "name": "Mistral-7B-Instruct-v0.2",
            "type": "local",
            "memory": "8GB+ GPU",
            "speed": "fast",
            "quality": "high",
            "free": True,
            "huggingface": "mistralai/Mistral-7B-Instruct-v0.2",
        },
        "phi-2": {
            "name": "phi-2",
            "type": "local",
            "memory": "4GB+ GPU",
            "speed": "very fast",
            "quality": "medium",
            "free": True,
            "huggingface": "microsoft/phi-2",
        },
        "llama-2-7b": {
            "name": "Llama 2 7B Chat",
            "type": "local",
            "memory": "8GB+ GPU",
            "speed": "medium",
            "quality": "high",
            "free": True,
            "huggingface": "meta-llama/Llama-2-7b-chat-hf",
        },
    }
    
    # Cloud models (free tier available)
    CLOUD_MODELS = {
        "mistral-tiny": {
            "name": "Mistral Tiny",
            "type": "cloud",
            "api": "mistral",
            "free_tier": "Yes",
            "speed": "fast",
            "quality": "medium",
        },
        "mistral-small": {
            "name": "Mistral Small",
            "type": "cloud",
            "api": "mistral",
            "free_tier": "Yes (limited)",
            "speed": "fast",
            "quality": "high",
        },
        "gemini-1.5-flash": {
            "name": "Gemini 1.5 Flash",
            "type": "cloud",
            "api": "google",
            "free_tier": "Yes (limited)",
            "speed": "fast",
            "quality": "high",
        },
    }
    
    @classmethod
    def get_model_info(cls, model_name: str) -> Optional[Dict]:
        """Get information about a specific model"""
        if model_name in cls.LOCAL_MODELS:
            return cls.LOCAL_MODELS[model_name]
        elif model_name in cls.CLOUD_MODELS:
            return cls.CLOUD_MODELS[model_name]
        return None
    
    @classmethod
    def get_recommended_models(cls, gpu_memory: Optional[int] = None) -> List[Dict]:
        """Get recommended models based on available resources"""
        recommendations = []
        
        if gpu_memory:
            # Filter local models by memory
            for name, info in cls.LOCAL_MODELS.items():
                required = info.get("memory", "8GB+")
                if gpu_memory >= 8 and "8GB+" in required:
                    recommendations.append(info)
                elif gpu_memory >= 4 and "4GB+" in required:
                    recommendations.append(info)
        
        # Add cloud models
        for name, info in cls.CLOUD_MODELS.items():
            recommendations.append(info)
        
        return recommendations


class ReviewGenerator:
    """
    Generates reviews using AI models or templates
    """
    
    def __init__(self, config: Optional[ReviewConfig] = None):
        self.config = config or ReviewConfig()
        self.persona = RickyPersonna()
        self.template_engine = ReviewTemplateEngine()
        self.better_template_engine = BetterTemplateEngine()
    
    def generate_review(
        self,
        product: ProductInfo,
        use_ai: bool = True,
        model: Optional[str] = None,
        notes: Optional[str] = None,
    ) -> Review:
        """
        Generate a review for a product
        
        Args:
            product: Product information
            use_ai: Whether to use AI model
            model: Specific AI model to use
            notes: Additional notes/context
        
        Returns:
            Generated Review object
        """
        if use_ai and model:
            return self._generate_with_ai(product, model, notes)
        else:
            return self._generate_with_template(product, notes)
    
    def _generate_with_ai(
        self,
        product: ProductInfo,
        model: str,
        notes: Optional[str] = None,
    ) -> Review:
        """
        Generate review using AI model
        
        This would integrate with actual AI APIs or local models.
        For demo purposes, we'll use the template engine.
        """
        # In a real implementation, this would call the AI API
        # For now, use template engine as fallback
        return self._generate_with_template(product, notes)
    
    def _generate_with_template(
        self,
        product: ProductInfo,
        notes: Optional[str] = None,
    ) -> Review:
        """
        Generate review using templates and persona
        """
        # Determine rating based on product info
        rating = self._determine_rating(product)
        
        # Generate findings
        findings = self._generate_findings(product)
        
        # Generate review text using better template engine
        review_text = self.better_template_engine.generate_review_text(
            product, rating, notes
        )
        
        # Clean up text
        review_text = self.persona.clean_hyphenated_compounds(review_text)
        
        # Create review object
        review = Review(
            product=product,
            findings=findings,
            rating=rating,
            text=review_text,
            notes=notes,
        )
        
        # Add tags
        review.tags = self._generate_tags(product, rating)
        
        return review
    
    def _determine_rating(self, product: ProductInfo) -> Rating:
        """Determine rating based on product info"""
        # Default to 5 stars
        rating = Rating.FIVE
        
        # Check for issues in description or notes
        if product.description:
            issues = [
                "minor", "small", "slight", "limited", 
                "not perfect", "could be better", "trade-off"
            ]
            if any(issue in product.description.lower() for issue in issues):
                rating = Rating.FOUR
        
        # Randomly assign some 4-star ratings (10-15%)
        if random.random() < 0.12:
            rating = Rating.FOUR
        
        return rating
    
    def _generate_findings(self, product: ProductInfo) -> str:
        """Generate the findings summary"""
        if product.description:
            # Use product description
            return product.description.split(".")[0] + "."
        
        # Generate based on category
        category = product.category or ""
        
        templates = {
            "electronics": [
                f"{product.name} delivers reliable performance",
                f"Solid {category} solution",
                f"Handles {product.specs.get('frequency', 'signals') if product.specs else 'tasks'} well",
            ],
            "tools": [
                f"{product.name} makes work easier",
                f"Durable {category} for daily use",
                f"Precise {category} for accurate results",
            ],
            "automotive": [
                f"{product.name} fits perfectly",
                f"Reliable {category} for vehicles",
                f"Easy installation for {product.name}",
            ],
            "home": [
                f"{product.name} improves home organization",
                f"Stylish and functional {category}",
                f"Practical {category} solution",
            ],
        }
        
        category_lower = category.lower()
        for cat, templates_list in templates.items():
            if cat in category_lower:
                return random.choice(templates_list)
        
        return f"{product.name} performs as expected"
    
    def _generate_tags(self, product: ProductInfo, rating: Rating) -> List[str]:
        """Generate tags for the review"""
        tags = []
        
        # Category tag
        if product.category:
            tags.append(product.category.lower().replace(" ", "-"))
        
        # Rating tag
        tags.append(f"{rating.value}-star")
        
        # Brand tag
        if product.brand:
            tags.append(product.brand.lower())
        
        # Price range tag
        if product.price:
            if product.price < 20:
                tags.append("budget")
            elif product.price < 50:
                tags.append("mid-range")
            else:
                tags.append("premium")
        
        return tags


class ReviewTemplateEngine:
    """
    Template-based review generation
    """
    
    def __init__(self):
        self.persona = RickyPersonna()
        self.templates = self._load_templates()
    
    def _load_templates(self) -> Dict[str, List[str]]:
        """Load review templates"""
        return {
            "intro": [
                "I {action} a good bit, and {product} is one of those things you don't think about until you need it.",
                "{context} This {product} {performance}.",
                "For {use_case}, this {product} {benefit}.",
                "I've been using {product} for {duration}, and it {result}.",
                "When {situation}, this {product} {solution}.",
            ],
            "technical_details": [
                "The {feature} is {description}, which means {benefit}.",
                "It {action} {spec} without {problem}.",
                "The {material} {quality}, and it {performance}.",
                "{Spec} {value} is right for {use_case}.",
                "No {problem} with this {product}.",
            ],
            "personal_experience": [
                "I used it for {task}, and it {result}.",
                "Took it out {where}, and it {performance}.",
                "After {duration} of use, it {status}.",
                "{Situation}, and this handled it {adverb}.",
                "The first time I {action}, it {result}.",
            ],
            "comparison": [
                "Unlike {alternative}, this {advantage}.",
                "Better than {alternative} because {reason}.",
                "Compared to {alternative}, this {difference}.",
                "Not like {alternative} that {problem}.",
                "Where {alternative} {problem}, this {solution}.",
            ],
            "limitation": [
                "Four stars because {reason}.",
                "The only downside is {issue}.",
                "Not perfect, but {compensation}.",
                "Could be improved by {suggestion}.",
                "It's not {ideal}, but {acceptance}.",
            ],
            "conclusion": [
                "Does what it says, no drama.",
                "Good product, worth the price.",
                "Does its one job right.",
                "Hard to argue with that.",
                "Would buy again.",
                "Recommended.",
                "Earned its keep.",
                "Stays in the {location}.",
            ],
        }
    
    def generate_review_text(
        self,
        product: ProductInfo,
        rating: Rating,
        notes: Optional[str] = None,
    ) -> str:
        """
        Generate review text using templates
        
        Args:
            product: Product information
            rating: Rating to give
            notes: Additional notes
        
        Returns:
            Generated review text
        """
        # Get category-specific templates
        category = product.category or "general"
        
        # Build review sections
        sections = []
        
        # Introduction - always start with context
        intro = self._generate_intro(product)
        sections.append(intro)
        
        # Technical details - add specific product details
        if product.specs or product.features or product.description:
            tech_detail = self._generate_technical_detail(product)
            sections.append(tech_detail)
        
        # Personal experience - always include
        experience = self._generate_experience(product)
        sections.append(experience)
        
        # Comparison (sometimes)
        if random.random() > 0.4:
            comparison = self._generate_comparison(product)
            sections.append(comparison)
        
        # Limitation (for 4-star reviews)
        if rating == Rating.FOUR:
            limitation = self._generate_limitation(product)
            sections.append(limitation)
        
        # Conclusion - always end with verdict
        conclusion = self._generate_conclusion(product, rating)
        sections.append(conclusion)
        
        # Combine sections with better flow
        review_text = " ".join(sections)
        
        # Clean up
        review_text = review_text.replace("  ", " ")
        review_text = review_text.strip()
        
        # Capitalize first letter
        if review_text:
            review_text = review_text[0].upper() + review_text[1:]
        
        # Ensure minimum length by adding more details if needed
        if len(review_text.split()) < 80:
            # Add an additional detail
            additional = self._generate_additional_detail(product, rating)
            review_text = f"{review_text} {additional}"
        
        return review_text
    
    def _generate_intro(self, product: ProductInfo) -> str:
        """Generate introduction - always first person, more natural"""
        product_ref = self._get_product_ref(product)
        
        templates = [
            f"I {self._get_action(product)} a good bit, and {product_ref} is one of those things you don't think about until you need it.",
            f"I {self._get_action(product)} {product_ref} for {self._get_use_case(product)}, and it {self._get_result(product)}.",
            f"I've been using {product_ref} for {self._get_duration()}, and it {self._get_result(product)}.",
            f"I keep {product_ref} around for {self._get_use_case(product)}, and it {self._get_benefit(product)}.",
            f"I picked up {product_ref} to {self._get_purpose()}, and it {self._get_performance(product)}.",
            f"When I need to {self._get_use_case(product)}, I grab {product_ref} and it {self._get_benefit(product)}.",
            f"{product_ref} is what I reach for when {self._get_situation()}.",
        ]
        return random.choice(templates)
    
    def _generate_technical_detail(self, product: ProductInfo) -> str:
        """Generate technical detail"""
        if product.description:
            # Use the description if available
            return f"{product.description}."
        
        if product.specs:
            spec, value = random.choice(list(product.specs.items()))
            return f"The {spec} is {value}, which means {self._get_benefit_from_spec(spec)}."
        
        if product.features:
            feature = random.choice(product.features)
            return f"The {feature} works as expected, with no issues so far."
        
        product_ref = self._get_product_ref(product)
        quality = self._get_quality_descriptor()
        
        templates = [
            f"{product_ref} is {quality} and {self._get_another_quality()}.",
            f"The construction is {quality}, and it {self._get_performance(product)}.",
            f"It's built {quality}, which is what you want in {self._get_use_case(product)}.",
        ]
        return random.choice(templates)
    
    def _generate_experience(self, product: ProductInfo) -> str:
        """Generate personal experience"""
        product_ref = self._get_product_ref(product)
        
        templates = [
            f"I used {product_ref} for {self._get_use_case(product)}, and it {self._get_result(product)}.",
            f"Took {product_ref} out {self._get_location()}, and it {self._get_performance(product)}.",
            f"After {self._get_duration()} of use, {product_ref} {self._get_status()}.",
            f"{product_ref} {self._get_performance(product)} when I {self._get_action(product)}.",
            f"I put {product_ref} to the test with {self._get_use_case(product)}, and it {self._get_result(product)}.",
        ]
        return random.choice(templates)
    
    def _generate_comparison(self, product: ProductInfo) -> str:
        """Generate comparison"""
        alternatives = [
            "the cheap version",
            "what I had before",
            "similar products",
            "other brands",
            "the last one I bought",
        ]
        
        advantages = [
            "holds up better",
            "works more reliably",
            "lasts longer",
            "performs better",
            "is more durable",
        ]
        
        return f"Unlike {random.choice(alternatives)}, this {random.choice(advantages)}."
    
    def _generate_limitation(self, product: ProductInfo) -> str:
        """Generate limitation for 4-star reviews"""
        limitations = [
            f"Four stars because the {self._get_limitation_feature(product)} could be better.",
            f"The only downside is {self._get_limitation_issue(product)}.",
            f"Not perfect, but {self._get_compensation()}.",
        ]
        return random.choice(limitations)
    
    def _generate_conclusion(self, product: ProductInfo, rating: Rating) -> str:
        """Generate conclusion"""
        if rating == Rating.FIVE:
            conclusions = [
                "Does what it says, no drama.",
                "Good product, worth the price.",
                "Does its one job right.",
                "Hard to argue with that.",
                f"Would buy again for {self._get_use_case(product)}.",
                "Recommended.",
            ]
        else:
            conclusions = [
                "Still a good product overall.",
                "Worth it despite the minor issue.",
                "Does the job well enough.",
                "A solid choice.",
            ]
        
        return random.choice(conclusions)
    
    def _get_action(self, product: ProductInfo) -> str:
        """Get appropriate action verb"""
        category = product.category or ""
        
        actions = {
            "electronics": ["solder", "test", "work with", "repair"],
            "tools": ["build", "fix", "work on", "use"],
            "automotive": ["work on", "drive", "maintain", "repair"],
            "home": ["organize", "improve", "maintain", "use"],
            "outdoor": ["use", "take", "hunt", "fish"],
        }
        
        for cat, verbs in actions.items():
            if cat in category.lower():
                return random.choice(verbs)
        
        return random.choice(["use", "work with", "need"])
    
    def _get_product_ref(self, product: ProductInfo) -> str:
        """Get product reference"""
        if product.name:
            # Use a simplified version
            name = product.name.split(" ")[0] if " " in product.name else product.name
            # Handle special characters
            name = name.replace("\u2109", "").replace("\u2103", "").replace("\u00b0", "")
            return name
        return "it"
    
    def _get_performance(self, product: ProductInfo) -> str:
        """Get performance description"""
        performances = [
            "performs well",
            "does the job",
            "works great",
            "handles it",
            "delivers",
        ]
        return random.choice(performances)
    
    def _get_use_case(self, product: ProductInfo) -> str:
        """Get use case"""
        if product.use_case:
            return product.use_case
        
        category = product.category or ""
        use_cases = {
            "electronics": ["electronics work", "my projects", "the bench"],
            "tools": ["shop work", "projects", "repairs"],
            "automotive": ["my truck", "vehicles", "automotive work"],
            "home": ["home use", "daily use", "around the house"],
            "outdoor": ["outdoor activities", "field use", "the property"],
        }
        
        for cat, cases in use_cases.items():
            if cat in category.lower():
                return random.choice(cases)
        
        return "what I need"
    
    def _get_purpose(self) -> str:
        """Get purpose for using product"""
        purposes = [
            "solve a problem",
            "handle a specific task",
            "replace an old one",
            "try something new",
            "improve my setup",
            "fix an issue",
            "upgrade my gear",
        ]
        return random.choice(purposes)
    
    def _get_situation(self) -> str:
        """Get a situation for using product"""
        situations = [
            "I'm working on a project",
            "something needs fixing",
            "I need to get the job done",
            "I'm in the workshop",
            "I'm out in the field",
            "I need a reliable solution",
        ]
        return random.choice(situations)
    
    def _get_benefit(self, product: ProductInfo) -> str:
        """Get benefit description"""
        benefits = [
            "makes things easier",
            "saves time",
            "improves results",
            "solves the problem",
            "does what it should",
        ]
        return random.choice(benefits)
    
    def _get_result(self, product: ProductInfo) -> str:
        """Get result description"""
        results = [
            "worked perfectly",
            "did the job",
            "performed well",
            "exceeded expectations",
            "was exactly what I needed",
        ]
        return random.choice(results)
    
    def _get_duration(self) -> str:
        """Get duration"""
        durations = [
            "a few weeks",
            "a month",
            "a couple of months",
            "several projects",
            "a while",
        ]
        return random.choice(durations)
    
    def _get_location(self) -> str:
        """Get location"""
        locations = [
            "in the workshop",
            "on the property",
            "in the truck",
            "to the job site",
            "in the field",
        ]
        return random.choice(locations)
    
    def _get_status(self) -> str:
        """Get status"""
        statuses = [
            "has held up well",
            "is still going strong",
            "hasn't missed a beat",
            "works like new",
            "has been reliable",
        ]
        return random.choice(statuses)
    
    def _get_quality_descriptor(self) -> str:
        """Get quality descriptor"""
        descriptors = [
            "solid",
            "durable",
            "well-made",
            "sturdy",
            "reliable",
        ]
        return random.choice(descriptors)
    
    def _get_benefit_from_spec(self, spec: str) -> str:
        """Get benefit from spec"""
        spec_lower = spec.lower()
        
        if any(x in spec_lower for x in ["frequency", "band", "range"]):
            return "it covers my needs"
        elif any(x in spec_lower for x in ["material", "construction"]):
            return "it will last"
        elif any(x in spec_lower for x in ["size", "length", "dimension"]):
            return "it fits my applications"
        else:
            return "it performs well"
    
    def _get_another_quality(self) -> str:
        """Get another quality descriptor"""
        qualities = [
            "durable",
            "reliable",
            "well-made",
            "sturdy",
            "solid",
            "dependable",
        ]
        return random.choice(qualities)
    
    def _get_limitation_feature(self, product: ProductInfo) -> str:
        """Get limitation feature"""
        if product.features:
            return random.choice(product.features).lower()
        
        features = [
            "mount",
            "connector",
            "material",
            "design",
            "price",
            "size",
        ]
        return random.choice(features)
    
    def _get_limitation_issue(self, product: ProductInfo) -> str:
        """Get limitation issue"""
        issues = [
            "could grip better",
            "is a bit flimsy",
            "requires some patience",
            "isn't perfect",
            "has a minor flaw",
        ]
        return random.choice(issues)
    
    def _get_compensation(self) -> str:
        """Get compensation"""
        compensations = [
            "it does the job well",
            "the price is right",
            "it's still a good value",
            "it performs where it matters",
        ]
        return random.choice(compensations)
    
    def _generate_additional_detail(self, product: ProductInfo, rating: Rating) -> str:
        """Generate additional detail to meet minimum length"""
        details = [
            f"The {self._get_feature(product)} is {self._get_quality_descriptor()}.",
            f"It {self._get_action(product)} without {self._get_problem()}.",
            f"For {self._get_use_case(product)}, it {self._get_benefit(product)}.",
            f"I {self._get_personal_action()} it {self._get_adverb()}.",
        ]
        return random.choice(details)
    
    def _get_feature(self, product: ProductInfo) -> str:
        """Get a feature to describe"""
        if product.features:
            return random.choice(product.features).lower()
        
        features = ["construction", "design", "material", "build", "quality"]
        return random.choice(features)
    
    def _get_problem(self) -> str:
        """Get a problem to avoid"""
        problems = [
            "any issues",
            "problems",
            "complaints",
            "trouble",
            "difficulty",
        ]
        return random.choice(problems)
    
    def _get_personal_action(self) -> str:
        """Get a personal action verb"""
        actions = [
            "like",
            "appreciate",
            "enjoy",
            "use",
            "recommend",
        ]
        return random.choice(actions)
    
    def _get_adverb(self) -> str:
        """Get an adverb"""
        adverbs = [
            "a lot",
            "regularly",
            "often",
            "frequently",
            "without hesitation",
        ]
        return random.choice(adverbs)


class VineReviewer:
    """
    Main Vine Reviewer class
    Handles review generation, management, and batch processing
    """
    
    def __init__(
        self,
        config: Optional[ReviewConfig] = None,
        model: Optional[str] = None,
    ):
        """
        Initialize the Vine Reviewer
        
        Args:
            config: Review configuration
            model: AI model to use (None for template-based)
        """
        self.config = config or ReviewConfig()
        self.model = model
        self.generator = ReviewGenerator(self.config)
        self.persona = RickyPersonna()
        self.batch: Optional[ReviewBatch] = None
        self.reviews: List[Review] = []
    
    def create_review(
        self,
        product: Union[ProductInfo, Dict],
        notes: Optional[str] = None,
    ) -> Review:
        """
        Create a review for a product
        
        Args:
            product: Product information (ProductInfo or dict)
            notes: Additional notes
        
        Returns:
            Generated Review
        """
        if isinstance(product, dict):
            product = ProductInfo(**product)
        
        review = self.generator.generate_review(
            product=product,
            use_ai=bool(self.model),
            model=self.model,
            notes=notes,
        )
        
        self.reviews.append(review)
        return review
    
    def create_batch(self, batch_name: str = "Vine Reviews"):
        """Create a new review batch"""
        self.batch = ReviewBatch(batch_name=batch_name)
    
    def add_to_batch(self, review: Review):
        """Add a review to the current batch"""
        if self.batch:
            self.batch.add_review(review)
        else:
            self.create_batch()
            self.batch.add_review(review)
    
    def process_batch(
        self,
        products: List[Union[ProductInfo, Dict]],
        batch_name: str = "Vine Reviews",
    ) -> ReviewBatch:
        """
        Process a batch of products
        
        Args:
            products: List of products to review
            batch_name: Name for the batch
        
        Returns:
            ReviewBatch with all reviews
        """
        self.create_batch(batch_name)
        
        for product in products:
            if isinstance(product, dict):
                product = ProductInfo(**product)
            
            review = self.create_review(product)
            self.add_to_batch(review)
        
        return self.batch
    
    def save_batch(
        self,
        path: Union[str, Path],
        format: str = "markdown",
    ):
        """
        Save batch to file
        
        Args:
            path: File path to save to
            format: Format (markdown, json, amazon)
        """
        if not self.batch:
            raise ValueError("No batch to save")
        
        path = Path(path)
        
        if format == "markdown":
            content = self.batch.to_markdown()
        elif format == "json":
            content = json.dumps(
                [r.to_dict() for r in self.batch.reviews],
                indent=2,
            )
        elif format == "amazon":
            content = self.batch.to_amazon_format()
        else:
            raise ValueError(f"Unknown format: {format}")
        
        path.write_text(content, encoding="utf-8")
        return path
    
    def load_batch(self, path: Union[str, Path]) -> ReviewBatch:
        """
        Load batch from file
        
        Args:
            path: File path to load from
        
        Returns:
            ReviewBatch
        """
        path = Path(path)
        content = path.read_text(encoding="utf-8")
        
        # Try to detect format
        if path.suffix == ".json":
            data = json.loads(content)
            reviews = [
                Review(**r) for r in data
            ]
            batch = ReviewBatch(reviews=reviews)
        elif path.suffix in [".md", ".markdown", ".txt"]:
            # Parse markdown or text
            batch = self._parse_markdown_batch(content)
        else:
            raise ValueError(f"Unknown file format: {path.suffix}")
        
        self.batch = batch
        self.reviews = batch.reviews
        return batch
    
    def _parse_markdown_batch(self, content: str) -> ReviewBatch:
        """Parse markdown batch content"""
        # Simple parser - in a real implementation, use proper parsing
        reviews = []
        
        # Split by review separator
        sections = content.split("---")
        
        for section in sections:
            section = section.strip()
            if not section:
                continue
            
            # Try to parse review
            try:
                review = self._parse_markdown_review(section)
                if review:
                    reviews.append(review)
            except:
                continue
        
        return ReviewBatch(reviews=reviews)
    
    def _parse_markdown_review(self, content: str) -> Optional[Review]:
        """Parse a single review from markdown"""
        lines = content.split("\n")
        
        # Find product name (first line starting with #)
        product_name = None
        for line in lines:
            if line.startswith("#"):
                product_name = line.lstrip("# ").strip()
                break
        
        if not product_name:
            return None
        
        # Find findings
        findings = None
        for line in lines:
            if "Findings:" in line or "findings:" in line:
                findings = line.split(":", 1)[1].strip()
                break
        
        # Find rating
        rating = Rating.FIVE
        for line in lines:
            if "Rating:" in line or "rating:" in line:
                rating_str = line.split(":", 1)[1].strip()
                if "4/5" in rating_str:
                    rating = Rating.FOUR
                break
        
        # Find review text (everything after findings and rating)
        text_lines = []
        in_text = False
        for line in lines:
            if "Findings:" in line or "Rating:" in line:
                in_text = True
                continue
            if in_text and line.strip():
                text_lines.append(line)
        
        review_text = " ".join(text_lines).strip()
        
        product = ProductInfo(name=product_name)
        return Review(
            product=product,
            findings=findings or "",
            rating=rating,
            text=review_text,
        )
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics for current reviews"""
        if self.batch:
            return self.batch.get_statistics()
        
        ratings = [r.rating.value for r in self.reviews]
        five_star = ratings.count(5)
        four_star = ratings.count(4)
        
        return {
            "total": len(self.reviews),
            "five_star": five_star,
            "four_star": four_star,
            "five_star_percentage": (five_star / len(self.reviews) * 100) if self.reviews else 0,
            "avg_rating": sum(ratings) / len(ratings) if ratings else 0,
        }
    
    def validate_review(self, review: Union[Review, str]) -> Dict:
        """
        Validate a review against persona rules
        
        Args:
            review: Review to validate (Review object or text)
        
        Returns:
            Validation results
        """
        if isinstance(review, Review):
            text = review.text
        else:
            text = review
        
        return self.persona.validate_review(text, review.product.category if isinstance(review, Review) else None)
    
    def get_persona_info(self) -> str:
        """Get information about the current persona"""
        return self.persona.get_persona_description()
    
    def get_model_options(self) -> Dict[str, Dict]:
        """Get available model options"""
        return {
            "local": AIModelConfig.LOCAL_MODELS,
            "cloud": AIModelConfig.CLOUD_MODELS,
        }
    
    def get_recommended_models(self, gpu_memory: Optional[int] = None) -> List[Dict]:
        """Get recommended models based on resources"""
        return AIModelConfig.get_recommended_models(gpu_memory)
