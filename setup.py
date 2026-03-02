from setuptools import setup, find_packages

setup(
    name='fbi-gun-data-analysis',
    version='1.0.0',
    description='FBI NICS Firearm Background Check Data Analysis (Udacity DA Nanodegree)',
    author='Your Name',
    license='MIT',
    packages=find_packages(include=['src', 'src.*']),
    python_requires='>=3.8',
    install_requires=[
        'numpy>=1.24',
        'pandas>=2.0',
        'matplotlib>=3.7',
        'seaborn>=0.12',
    ],
    extras_require={
        'dev': ['pytest', 'pytest-cov', 'flake8', 'jupyter'],
    },
)
