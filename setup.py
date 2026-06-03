#!/usr/bin/env python
"""Setup script for LockLens."""

from setuptools import find_packages, setup

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

with open("locklens/__init__.py", "r", encoding="utf-8") as f:
    for line in f:
        if line.startswith("__version__"):
            version = line.split('"')[1]
            break
    else:
        version = "0.0.0"

setup(
    name="locklens",
    version=version,
    description="Lightweight terminal dependency lock file intelligent analysis engine",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="LockLens Contributors",
    url="https://github.com/locklens/locklens",
    license="MIT",
    packages=find_packages(include=["locklens", "locklens.*"]),
    python_requires=">=3.8",
    install_requires=[],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "locklens=locklens.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries",
        "Topic :: System :: Software Distribution",
        "Typing :: Typed",
    ],
)
