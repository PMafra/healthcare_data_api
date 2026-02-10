"""Database seeding script for development and testing.

This script populates the database with sample data including:
- Demo users
- Demo patients
- Sample medical notes from SOAP files

Usage:
    python scripts/seed.py
"""

import sys
from pathlib import Path

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))


def seed_database():
    """Seed the database with sample data."""
    print("🌱 Starting database seeding...")
    
    # TODO: Implement seeding logic in Part 1 and Part 2
    # This will include:
    # - Creating demo users
    # - Creating demo patients
    # - Loading SOAP notes from medical-notes/ directory
    
    print("✅ Database seeding complete!")
    print("ℹ️  Note: Full seeding implementation will be added in Part 1 and Part 2")


if __name__ == "__main__":
    seed_database()
