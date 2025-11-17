from setuptools import setup, find_packages
from pathlib import Path

# Read README.md for long_description
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8")

setup(
    name="enid",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[],  # Add any dependencies here if needed
    entry_points={
        "console_scripts": [
            "enid-py=enid.cli:main",  # Python backend (called by enid.bat)
        ],
    },
    scripts=["enid.bat"],  # Install enid.bat as the primary entry point
    author="Justin",
    author_email="micovillaflor.comsci.dev@gmail.com",
    description="ENID — Environment Navigator & Integrated Development",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/miiciiii/enid",
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development",
        "Topic :: Utilities",
    ],
    license="MIT",
    keywords=["cli", "development", "workspace", "project-management", "organization"],
    python_requires=">=3.10",
)
