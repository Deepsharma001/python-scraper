"""Setup configuration for the package"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_file = Path(__file__).parent / 'README.md'
long_description = readme_file.read_text(encoding='utf-8') if readme_file.exists() else ''

# Read requirements
requirements_file = Path(__file__).parent / 'requirements.txt'
requirements = []
if requirements_file.exists():
    requirements = [
        line.strip() 
        for line in requirements_file.read_text(encoding='utf-8').splitlines()
        if line.strip() and not line.startswith('#')
    ]

setup(
    name='withpoli-scraper',
    version='2.0.0',
    author='Deepak Sharma',
    author_email='SHARMADEEP5212@GMAIL.COM',
    description='A scalable web scraper for WithPoli job postings',
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/yourusername/withpoli-scraper',
    packages=find_packages(),
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'Topic :: Software Development :: Libraries :: Python Modules',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
    ],
    python_requires='>=3.8',
    install_requires=requirements,
    entry_points={
        'console_scripts': [
            'withpoli-scraper=run_scraper:main',
            'withpoli-api=app:main',
        ],
    },
    include_package_data=True,
    zip_safe=False,
)
