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
            "enid=enid.cli:main",  # Makes `enid` a global command
        ],
    },
    author="Justin",
    author_email="micovillaflor.comsci.dev@gmail.com",
    description="ENID — Environment Navigator & Integrated Development",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/miiciiii/enid",
    classifiers=[
        "Programming Language :: Python :: 3",
        "Operating System :: OS Independent",
        "Environment :: Console",
        "Intended Audience :: Developers",
    ],
    python_requires=">=3.10",
)
