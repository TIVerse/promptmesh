"""Setup script for promptmesh."""

from setuptools import setup, find_packages
from pathlib import Path

# Read version
version = {}
with open("promptmesh/__version__.py") as f:
    exec(f.read(), version)

# Read README
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

setup(
    name="promptmesh",
    version=version["__version__"],
    author=version["__author__"],
    author_email="your@email.com",
    description="Composable prompt graphs for Python",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/abhineeshpriyam/promptmesh",
    packages=find_packages(exclude=["tests", "tests.*", "examples", "docs"]),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.10",
    install_requires=[
        "pydantic>=2.5.0",
        "pyyaml>=6.0",
        "jinja2>=3.1.0",
        "httpx>=0.25.0",
    ],
    extras_require={
        "openai": ["openai>=1.3.0"],
        "anthropic": ["anthropic>=0.7.0"],
        "all": [
            "openai>=1.3.0",
            "anthropic>=0.7.0",
            "redis>=5.0.0",
            "qdrant-client>=1.7.0",
            "sentence-transformers>=2.2.0",
        ],
        "dev": [
            "pytest>=7.4.0",
            "pytest-asyncio>=0.21.0",
            "pytest-cov>=4.1.0",
            "black>=23.11.0",
            "ruff>=0.1.0",
            "mypy>=1.7.0",
        ],
    },
    license=version["__license__"],
)
