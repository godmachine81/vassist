"""
Command-line interface for Vine Reviewer
"""

import click
from pathlib import Path
from typing import Optional, List
import json

from .core import VineReviewer, ReviewConfig
from .models import ProductInfo, Rating
from .persona import RickyPersonna


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """Vine Reviewer - AI-powered Amazon Vine review assistant"""
    pass


@cli.command()
@click.argument("product_name")
@click.option("--category", "-c", help="Product category")
@click.option("--description", "-d", help="Product description")
@click.option("--brand", "-b", help="Product brand")
@click.option("--price", "-p", type=float, help="Product price")
@click.option("--output", "-o", help="Output file (default: print)")
@click.option("--notes", "-n", help="Additional notes")
def create(product_name, category, description, brand, price, output, notes):
    """Create a single review"""
    reviewer = VineReviewer()
    
    product = ProductInfo(
        name=product_name,
        category=category,
        description=description,
        brand=brand,
        price=price,
    )
    
    review = reviewer.create_review(product, notes=notes)
    
    if output:
        path = Path(output)
        if path.suffix == ".json":
            path.write_text(json.dumps(review.to_dict(), indent=2), encoding="utf-8")
        else:
            path.write_text(review.to_markdown(), encoding="utf-8")
        click.echo(f"Review saved to {output}")
    else:
        click.echo(review.to_markdown())


@cli.command()
@click.argument("products_file", type=click.Path(exists=True))
@click.option("--batch-name", "-n", default="Vine Reviews", help="Batch name")
@click.option("--output", "-o", help="Output file")
@click.option("--format", "-f", default="markdown", help="Output format (markdown, json, amazon)")
def batch(products_file, batch_name, output, format):
    """Process a batch of products"""
    reviewer = VineReviewer()
    
    # Load products
    products_file = Path(products_file)
    content = products_file.read_text(encoding="utf-8")
    
    # Try JSON first
    try:
        products = json.loads(content)
        products = [ProductInfo(**p) if isinstance(p, dict) else p for p in products]
    except json.JSONDecodeError:
        # Try line-separated JSON
        products = []
        for line in content.split("\n"):
            line = line.strip()
            if not line:
                continue
            try:
                products.append(ProductInfo(**json.loads(line)))
            except:
                products.append(ProductInfo(name=line))
    
    # Process batch
    batch = reviewer.process_batch(products, batch_name)
    
    # Output
    if output:
        reviewer.save_batch(output, format)
        click.echo(f"Batch saved to {output}")
    else:
        if format == "json":
            click.echo(json.dumps([r.to_dict() for r in batch.reviews], indent=2))
        else:
            click.echo(batch.to_markdown())
    
    # Show statistics
    stats = batch.get_statistics()
    click.echo(f"\nStatistics:")
    click.echo(f"  Total reviews: {stats['total']}")
    click.echo(f"  5-star: {stats['five_star']} ({stats['five_star_percentage']:.1f}%)")
    click.echo(f"  4-star: {stats['four_star']}")
    click.echo(f"  Average rating: {stats['avg_rating']:.2f}")


@cli.command()
@click.argument("batch_file", type=click.Path(exists=True))
@click.option("--format", "-f", default="markdown", help="Output format")
def load(batch_file, format):
    """Load and display a batch"""
    reviewer = VineReviewer()
    batch = reviewer.load_batch(batch_file)
    
    if format == "json":
        click.echo(json.dumps([r.to_dict() for r in batch.reviews], indent=2))
    else:
        click.echo(batch.to_markdown())
    
    stats = batch.get_statistics()
    click.echo(f"\nStatistics:")
    click.echo(f"  Total: {stats['total']}")
    click.echo(f"  5-star: {stats['five_star']}")
    click.echo(f"  4-star: {stats['four_star']}")


@cli.command()
@click.argument("text", nargs=-1)
@click.option("--category", "-c", help="Product category for context")
def validate(text, category):
    """Validate review text against persona rules"""
    reviewer = VineReviewer()
    
    review_text = " ".join(text)
    result = reviewer.validate_review(review_text)
    
    click.echo(f"Validation Results:")
    click.echo(f"  Valid: {result['valid']}")
    click.echo(f"  Score: {result['score']}/100")
    
    if result['issues']:
        click.echo(f"\n  Issues:")
        for issue in result['issues']:
            click.echo(f"    - {issue}")
    
    if result['suggestions']:
        click.echo(f"\n  Suggestions:")
        for suggestion in result['suggestions']:
            click.echo(f"    - {suggestion}")


@cli.command()
def persona():
    """Show persona information"""
    reviewer = VineReviewer()
    click.echo(reviewer.get_persona_info())


@cli.command()
def models():
    """Show available AI models"""
    reviewer = VineReviewer()
    models = reviewer.get_model_options()
    
    click.echo("Local Models (Resource-friendly):")
    for name, info in models['local'].items():
        click.echo(f"  {name}:")
        click.echo(f"    Name: {info['name']}")
        click.echo(f"    Memory: {info['memory']}")
        click.echo(f"    Quality: {info['quality']}")
        click.echo(f"    Free: {info['free']}")
        click.echo()
    
    click.echo("Cloud Models (Free tier available):")
    for name, info in models['cloud'].items():
        click.echo(f"  {name}:")
        click.echo(f"    Name: {info['name']}")
        click.echo(f"    API: {info.get('api', 'N/A')}")
        click.echo(f"    Free tier: {info.get('free_tier', 'No')}")
        click.echo(f"    Quality: {info['quality']}")
        click.echo()


@cli.command()
@click.option("--gpu-memory", "-m", type=int, help="Available GPU memory in GB")
def recommend(gpu_memory):
    """Get recommended models based on available resources"""
    reviewer = VineReviewer()
    models = reviewer.get_recommended_models(gpu_memory)
    
    click.echo(f"Recommended models for {gpu_memory or 'any'}GB GPU:")
    for model in models:
        click.echo(f"  - {model['name']} ({model['type']}): {model['quality']} quality")


if __name__ == "__main__":
    cli()
