# Sports Alchemy - College Football ETL Pipeline

A comprehensive data pipeline that extracts, transforms, and enriches college football statistics using AI-powered analysis.

## Overview

This pipeline combines data from multiple sources and enhances it with AI-generated insights:
- **API Data**: CollegeFootballData API for comprehensive team statistics
- **Web Scraping**: ESPN College Football pages for additional metrics  
- **AI Enrichment**: DeepSeek AI for generating summaries and anomaly detection

## Features

- 🏈 **Multi-source data extraction** from APIs and web scraping
- 🤖 **AI-powered enrichment** with summaries and anomaly detection
- 📊 **Flexible output formats** (CSV and JSON)
- 🔍 **Data quality controls** with cleaning and validation
- 🎭 **Dry-run mode** for testing with mock data
- 📝 **Comprehensive logging** and error handling
- ⚡ **Rate limiting** for API protection

## Quick Start

### Prerequisites

```bash
# Clone the repository (if using git)
git clone <repo-url>
cd sports-alchemy

# Install dependencies  
pip install -r requirements.txt

# Set up environment variables
echo "DEEPSEEK_API_KEY=your_api_key_here" > .env
```

### Basic Usage

```bash
# Extract data for Alabama's 2025 season, week 1 (dry-run mode)
python main.py --team "Alabama" --season 2025 --week 1 --limit 10 --out-format csv --dry-run

# Real data extraction (requires API access)
python main.py --team "Georgia" --season 2025 --limit 20 --out-format json

# Full season data
python main.py --team "Ohio State" --season 2025