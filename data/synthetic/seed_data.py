"""
Synthetic clinical dataset seeder for HealthAI Engine.
Exposes seed_database and generate_sample_pdf from backend.database.seed
"""

from backend.database.seed import seed_database, generate_sample_pdf

__all__ = ["seed_database", "generate_sample_pdf"]

if __name__ == "__main__":
    seed_database()
