"""
Data models for the Vine Reviewer System
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import uuid


class Rating(Enum):
    """Review rating options"""
    FOUR = 4
    FIVE = 5


@dataclass
class ProductInfo:
    """Information about a product to review"""
    name: str
    description: Optional[str] = None
    features: Optional[List[str]] = None
    category: Optional[str] = None
    price: Optional[float] = None
    brand: Optional[str] = None
    model: Optional[str] = None
    specs: Optional[Dict[str, Any]] = None
    use_case: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "features": self.features,
            "category": self.category,
            "price": self.price,
            "brand": self.brand,
            "model": self.model,
            "specs": self.specs,
            "use_case": self.use_case,
        }


@dataclass
class Review:
    """A complete Vine review"""
    product: ProductInfo
    findings: str
    rating: Rating
    text: str
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    created_at: datetime = field(default_factory=datetime.now)
    persona: str = "Ricky, Kentucky"
    notes: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "product": self.product.to_dict(),
            "findings": self.findings,
            "rating": self.rating.value,
            "text": self.text,
            "persona": self.persona,
            "notes": self.notes,
            "tags": self.tags,
            "created_at": self.created_at.isoformat(),
        }
    
    def to_markdown(self) -> str:
        """Format review as markdown"""
        return f"""## {self.product.name}

**Findings:** {self.findings}
**Rating:** {self.rating.value}/5

{self.text}

---
"""
    
    def to_amazon_format(self) -> str:
        """Format for Amazon Vine submission"""
        return f"{self.product.name}\nFindings: {self.findings}\nRating: {self.rating.value}/5\n{self.text}"


@dataclass
class ReviewBatch:
    """A batch of reviews"""
    reviews: List[Review] = field(default_factory=list)
    batch_name: str = "Unnamed Batch"
    created_at: datetime = field(default_factory=datetime.now)
    
    def add_review(self, review: Review):
        self.reviews.append(review)
    
    def to_markdown(self) -> str:
        """Format entire batch as markdown"""
        header = f"# {self.batch_name}\n\n"
        header += f"Total reviews: {len(self.reviews)}\n"
        header += f"Created: {self.created_at.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        header += "---\n\n"
        
        reviews_md = "\n\n".join([r.to_markdown() for r in self.reviews])
        return header + reviews_md
    
    def to_amazon_format(self) -> str:
        """Format entire batch for Amazon"""
        return "\n\n".join([r.to_amazon_format() for r in self.reviews])
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get batch statistics"""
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


@dataclass
class ReviewConfig:
    """Configuration for review generation"""
    persona: str = "Ricky, Kentucky"
    min_length: int = 100
    max_length: int = 500
    include_technical_details: bool = True
    include_personal_context: bool = True
    include_comparisons: bool = True
    include_limitations: bool = True
    use_hyphenated_compounds: bool = False
    repeat_catch_phrases: bool = False
    emphasize_size: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "persona": self.persona,
            "min_length": self.min_length,
            "max_length": self.max_length,
            "include_technical_details": self.include_technical_details,
            "include_personal_context": self.include_personal_context,
            "include_comparisons": self.include_comparisons,
            "include_limitations": self.include_limitations,
            "use_hyphenated_compounds": self.use_hyphenated_compounds,
            "repeat_catch_phrases": self.repeat_catch_phrases,
            "emphasize_size": self.emphasize_size,
        }
