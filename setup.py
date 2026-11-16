#!/usr/bin/env python3
"""
Setup script for Vine Reviewer System
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read long description
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8")

setup(
    name="vine-reviewer",
    version="1.0.0",
    description="AI-powered Amazon Vine review assistant with Ricky, Kentucky persona",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Vibe Code",
    author_email="",
    url="",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "python-dotenv>=1.0.0",
        "requests>=2.31.0",
        "pydantic>=2.5.0",
        "click>=8.1.0",
        "rich>=13.7.0",
        "textual>=0.45.0",
    ],
    entry_points={
        "console_scripts": [
            "vine-reviewer=vine_reviewer.cli:cli",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Utilities",
    ],
)
