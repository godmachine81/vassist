"""
Vine Reviewer System
A seamless, AI-powered Amazon Vine review assistant

Features:
- Generate authentic reviews in the "Ricky, Kentucky" voice
- Analyze and improve existing reviews
- Batch process multiple products
- Add notes and context on the fly
- Local or cloud AI model support
"""

from .core import VineReviewer, ReviewConfig, ProductInfo
from .models import Review, ReviewBatch
from .persona import RickyPersonna

__version__ = "1.0.0"
__all__ = [
    "VineReviewer",
    "ReviewConfig", 
    "ProductInfo",
    "Review",
    "ReviewBatch",
    "RickyPersonna",
]
