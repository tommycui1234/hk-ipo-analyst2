from setuptools import setup, find_packages

setup(
    name="hk-ipo-analyzer",
    version="1.0.0",
    description="HK IPO New Stock Analysis Tool - 10-point scoring system with A/B mechanism and allocation logic",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    author="tommycui1234",
    url="https://github.com/tommycui1234/hk-ipo-analyzer",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "requests>=2.25.0",
        "beautifulsoup4>=4.9.0",
    ],
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Financial and Insurance Industry",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
