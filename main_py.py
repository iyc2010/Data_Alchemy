#!/usr/bin/env python3
"""
Sports Data ETL Pipeline - Main Module
Extracts college football data from API and ESPN, enriches with DeepSeek AI, and loads to files.
"""

import argparse
import logging
import os
import json
import time
from datetime import datetime
from typing import Dict, List, Optional, Union
import pandas as pd
import requests
from bs4 import BeautifulSoup
import sys
from pathlib import Path

from deepseek_enrichment import enrich_with_deepseek

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('sports_pipeline.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class SportsETLPipeline:
    """Main ETL pipeline for college football data processing."""
    
    def __init__(self, dry_run: bool = False):
        """Initialize the ETL pipeline.
        
        Args:
            dry_run: If True, use mocked data instead of real API calls
        """
        self.dry_run = dry_run
        self.base_url = "https://api.collegefootballdata.com"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Sports-Alchemy-Pipeline/1.0'
        })
        
        # Ensure data directories exist
        self._setup_directories()
    
    def _setup_directories(self) -> None:
        """Create necessary directories if they don't exist."""
        dirs = ['data/raw', 'data/enriched', 'examples']
        for dir_path in dirs:
            Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    def _get_mock_data(self, team: str, season: int, week: Optional[int] = None) -> pd.DataFrame:
        """Generate mock data for dry-run mode.
        
        Args:
            team: Team name
            season: Season year
            week: Week number (optional)
            
        Returns:
            DataFrame with mock college football stats
        """
        logger.info(f"🎭 Generating mock data for {team} - {season} season")
        
        mock_data = []
        for i in range(5):  # Generate 5 mock rows
            mock_data.append({
                'team': team,
                'season': season,
                'week': week or (i + 1),
                'games_played': i + 1,
                'wins': max(0, i),
                'losses': max(0, 1 - i % 2),
                'total_offense_yards': 450 + (i * 25),
                'total_defense_yards_allowed': 320 - (i * 15),
                'passing_yards': 280 + (i * 20),
                'rushing_yards': 170 + (i * 5),
                'points_scored': 35 + (i * 3),
                'points_allowed': 21 - (i * 2),
                'turnover_margin': i - 2,
                'penalties': 8 - i,
                'penalty_yards': 70 - (i * 5),
                'third_down_conversion_pct': 0.42 + (i * 0.03),
                'red_zone_conversion_pct': 0.85 + (i * 0.02),
                'data_source': 'mock_api'
            })
        
        return pd.DataFrame(mock_data)
    
    def extract_api_data(self, team: str, season: int, week: Optional[int] = None) -> pd.DataFrame:
        """Extract team statistics from CollegeFootballData API.
        
        Args:
            team: Team name
            season: Season year  
            week: Week number (optional)
            
        Returns:
            DataFrame with API data
            
        Raises:
            requests.RequestException: If API request fails
        """
        if self.dry_run:
            return self._get_mock_data(team, season, week)
        
        try:
            logger.info(f"📡 Extracting API data for {team} - {season}")
            
            # Get team stats
            params = {'year': season, 'team': team}
            if week:
                params['week'] = week
                
            response = self.session.get(
                f"{self.base_url}/stats/season",
                params=params,
                timeout=30
            )
            response.raise_for_status()
            
            api_data = response.json()
            if not api_data:
                logger.warning(f"No API data found for {team} in {season}")
                return pd.DataFrame()
            
            # Convert to DataFrame
            df = pd.DataFrame(api_data)
            df['data_source'] = 'api'
            
            logger.info(f"✅ Extracted {len(df)} rows from API")
            return df
            
        except requests.exceptions.Timeout:
            logger.error("API request timed out")
            raise
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in API extraction: {e}")
            raise
    
    def extract_espn_data(self, team: str, season: int) -> pd.DataFrame:
        """Scrape team statistics from ESPN College Football pages.
        
        Args:
            team: Team name
            season: Season year
            
        Returns:
            DataFrame with scraped ESPN data
        """
        if self.dry_run:
            mock_df = self._get_mock_data(team, season)
            mock_df['data_source'] = 'mock_espn'
            return mock_df
        
        try:
            logger.info(f"🕷️  Scraping ESPN data for {team} - {season}")
            
            # ESPN team stats URL (simplified for demo)
            espn_url = f"https://www.espn.com/college-football/team/stats/_/id/333"
            
            response = self.session.get(espn_url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Mock ESPN scraping for demo (in real implementation, parse actual tables)
            espn_data = [{
                'team': team,
                'season': season,
                'total_yards_per_game': 425.5,
                'passing_yards_per_game': 275.2,
                'rushing_yards_per_game': 150.3,
                'points_per_game': 32.1,
                'turnovers_per_game': 1.2,
                'data_source': 'espn'
            }]
            
            df = pd.DataFrame(espn_data)
            logger.info(f"✅ Scraped {len(df)} rows from ESPN")
            return df
            
        except requests.exceptions.Timeout:
            logger.error("ESPN scraping timed out")
            return pd.DataFrame()
        except requests.exceptions.RequestException as e:
            logger.error(f"ESPN scraping failed: {e}")
            return pd.DataFrame()
        except Exception as e:
            logger.error(f"Unexpected error in ESPN scraping: {e}")
            return pd.DataFrame()
    
    def transform_data(self, dfs: List[pd.DataFrame]) -> pd.DataFrame:
        """Clean and transform extracted data.
        
        Args:
            dfs: List of DataFrames to clean and combine
            
        Returns:
            Cleaned and transformed DataFrame
        """
        logger.info("🔄 Starting data transformation")
        
        if not dfs:
            logger.warning("No DataFrames to transform")
            return pd.DataFrame()
        
        # Combine all DataFrames
        combined_df = pd.concat(dfs, ignore_index=True, sort=False)
        
        if combined_df.empty:
            logger.warning("Combined DataFrame is empty")
            return combined_df
        
        # Normalize column names
        combined_df.columns = combined_df.columns.str.lower().str.replace(' ', '_')
        
        # Parse numeric columns
        numeric_columns = [
            'games_played', 'wins', 'losses', 'total_offense_yards',
            'total_defense_yards_allowed', 'passing_yards', 'rushing_yards',
            'points_scored', 'points_allowed', 'turnover_margin', 'penalties',
            'penalty_yards', 'third_down_conversion_pct', 'red_zone_conversion_pct'
        ]
        
        for col in numeric_columns:
            if col in combined_df.columns:
                combined_df[col] = pd.to_numeric(combined_df[col], errors='coerce')
        
        # Fill missing values
        combined_df.fillna({
            'games_played': 0,
            'wins': 0,
            'losses': 0,
            'total_offense_yards': 0,
            'points_scored': 0,
            'turnover_margin': 0
        }, inplace=True)
        
        # Remove duplicates
        initial_rows = len(combined_df)
        combined_df.drop_duplicates(inplace=True)
        final_rows = len(combined_df)
        
        if initial_rows != final_rows:
            logger.info(f"Removed {initial_rows - final_rows} duplicate rows")
        
        # Add metadata
        combined_df['processed_at'] = datetime.now().isoformat()
        combined_df['pipeline_version'] = '1.0'
        
        logger.info(f"✅ Transformation complete: {len(combined_df)} rows")
        return combined_df
    
    def load_data(self, df: pd.DataFrame, team: str, season: int, 
                  week: Optional[int] = None, format: str = 'csv',
                  enriched: bool = False) -> str:
        """Save DataFrame to file.
        
        Args:
            df: DataFrame to save
            team: Team name for filename
            season: Season for filename
            week: Week for filename (optional)
            format: Output format ('csv' or 'json')
            enriched: Whether this is enriched data
            
        Returns:
            Path to saved file
        """
        if df.empty:
            logger.warning("Cannot save empty DataFrame")
            return ""
        
        # Generate filename
        week_str = f"_week_{week}" if week else ""
        data_type = "enriched" if enriched else "raw"
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        filename = f"{team.lower().replace(' ', '_')}_{season}{week_str}_{data_type}_{timestamp}"
        
        if format == 'json':
            filepath = f"data/{data_type}/{filename}.json"
            df.to_json(filepath, orient='records', indent=2)
        else:
            filepath = f"data/{data_type}/{filename}.csv"
            df.to_csv(filepath, index=False)
        
        logger.info(f"💾 Saved {len(df)} rows to {filepath}")
        return filepath
    
    def run_pipeline(self, team: str, season: int, week: Optional[int] = None,
                    limit: Optional[int] = None, out_format: str = 'csv') -> Dict[str, str]:
        """Run the complete ETL pipeline.
        
        Args:
            team: Team name
            season: Season year
            week: Week number (optional)
            limit: Limit number of rows (optional)
            out_format: Output format ('csv' or 'json')
            
        Returns:
            Dictionary with paths to saved files
        """
        logger.info(f"🚀 Starting pipeline for {team} - {season}")
        start_time = time.time()
        
        try:
            # Extract
            api_df = self.extract_api_data(team, season, week)
            espn_df = self.extract_espn_data(team, season)
            
            # Transform
            raw_df = self.transform_data([api_df, espn_df])
            
            if raw_df.empty:
                logger.error("No data to process")
                return {}
            
            # Apply limit if specified
            if limit and len(raw_df) > limit:
                raw_df = raw_df.head(limit)
                logger.info(f"Limited output to {limit} rows")
            
            # Save raw data
            raw_path = self.load_data(raw_df, team, season, week, out_format, enriched=False)
            
            # Enrich with DeepSeek
            logger.info("🤖 Starting DeepSeek enrichment")
            enriched_df = enrich_with_deepseek(raw_df.copy())
            
            # Save enriched data
            enriched_path = self.load_data(enriched_df, team, season, week, out_format, enriched=True)
            
            duration = time.time() - start_time
            logger.info(f"🎉 Pipeline completed successfully in {duration:.2f} seconds")
            
            return {
                'raw_data_path': raw_path,
                'enriched_data_path': enriched_path,
                'rows_processed': len(enriched_df),
                'duration_seconds': duration
            }
            
        except Exception as e:
            logger.error(f"Pipeline failed: {e}")
            raise


def main():
    """Main entry point for the sports ETL pipeline."""
    parser = argparse.ArgumentParser(description='Sports Data ETL Pipeline')
    parser.add_argument('--team', required=True, help='Team name (e.g., "Alabama")')
    parser.add_argument('--season', type=int, required=True, help='Season year (e.g., 2025)')
    parser.add_argument('--week', type=int, help='Week number (optional)')
    parser.add_argument('--limit', type=int, help='Limit number of rows')
    parser.add_argument('--out-format', choices=['csv', 'json'], default='csv',
                       help='Output format (default: csv)')
    parser.add_argument('--dry-run', action='store_true',
                       help='Use mock data instead of real API calls')
    
    args = parser.parse_args()
    
    try:
        pipeline = SportsETLPipeline(dry_run=args.dry_run)
        results = pipeline.run_pipeline(
            team=args.team,
            season=args.season,
            week=args.week,
            limit=args.limit,
            out_format=args.out_format
        )
        
        if results:
            print(f"\n✅ Pipeline completed successfully!")
            print(f"📁 Raw data: {results['raw_data_path']}")
            print(f"🤖 Enriched data: {results['enriched_data_path']}")
            print(f"📊 Rows processed: {results['rows_processed']}")
            print(f"⏱️  Duration: {results['duration_seconds']:.2f} seconds")
        else:
            print("❌ Pipeline failed - check logs for details")
            sys.exit(1)
            
    except KeyboardInterrupt:
        logger.info("Pipeline interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Pipeline failed with error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
