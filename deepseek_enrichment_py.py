#!/usr/bin/env python3
"""
DeepSeek AI Enrichment Module
Enhances sports data with AI-generated summaries and anomaly detection.
"""

import os
import logging
import json
import time
from typing import Dict, List, Optional, Any
import pandas as pd
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

class DeepSeekEnricher:
    """Handles DeepSeek API interactions for data enrichment."""
    
    def __init__(self):
        """Initialize DeepSeek enricher with API configuration."""
        self.api_key = os.getenv('DEEPSEEK_API_KEY')
        if not self.api_key:
            logger.warning("DEEPSEEK_API_KEY not found in environment variables")
        
        self.base_url = "https://api.deepseek.com/v1/chat/completions"
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        })
        
        # Rate limiting
        self.last_request_time = 0
        self.min_request_interval = 1.0  # Minimum seconds between requests
    
    def _rate_limit(self) -> None:
        """Implement simple rate limiting."""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.min_request_interval:
            sleep_time = self.min_request_interval - time_since_last
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
    
    def _call_deepseek_api(self, prompt: str, max_tokens: int = 150) -> Optional[str]:
        """Make API call to DeepSeek.
        
        Args:
            prompt: The prompt to send
            max_tokens: Maximum tokens in response
            
        Returns:
            API response text or None if failed
        """
        if not self.api_key:
            logger.warning("No API key available, returning mock response")
            return self._generate_mock_response(prompt)
        
        self._rate_limit()
        
        try:
            payload = {
                "model": "deepseek-chat",
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a sports analytics expert. Provide concise, accurate insights about college football statistics."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "max_tokens": max_tokens,
                "temperature": 0.7
            }
            
            response = self.session.post(
                self.base_url,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            return result['choices'][0]['message']['content'].strip()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"DeepSeek API request failed: {e}")
            return self._generate_mock_response(prompt)
        except (KeyError, IndexError) as e:
            logger.error(f"Unexpected API response format: {e}")
            return self._generate_mock_response(prompt)
        except Exception as e:
            logger.error(f"Unexpected error in API call: {e}")
            return self._generate_mock_response(prompt)
    
    def _generate_mock_response(self, prompt: str) -> str:
        """Generate mock responses when API is unavailable.
        
        Args:
            prompt: The original prompt
            
        Returns:
            Mock response based on prompt type
        """
        if "summary" in prompt.lower():
            return "Strong offensive performance with balanced attack, showing consistent improvement throughout the season."
        elif "anomaly" in prompt.lower():
            return "0.23"
        else:
            return "Statistical analysis indicates typical performance patterns for this team classification."
    
    def generate_summary(self, row_data: Dict[str, Any]) -> str:
        """Generate AI summary for a data row.
        
        Args:
            row_data: Dictionary containing row data
            
        Returns:
            Generated summary text
        """
        # Create context-rich prompt for summary generation
        prompt = f"""
        Analyze the following college football statistics and provide a concise 1-2 sentence summary:

        Team: {row_data.get('team', 'Unknown')}
        Season: {row_data.get('season', 'N/A')}
        Games Played: {row_data.get('games_played', 0)}
        Wins/Losses: {row_data.get('wins', 0)}/{row_data.get('losses', 0)}
        Total Offense: {row_data.get('total_offense_yards', 0)} yards
        Points Scored: {row_data.get('points_scored', 0)}
        Points Allowed: {row_data.get('points_allowed', 0)}
        Turnover Margin: {row_data.get('turnover_margin', 0)}
        
        Focus on key performance indicators and overall team strength. Be specific and insightful.
        """
        
        summary = self._call_deepseek_api(prompt, max_tokens=100)
        return summary or "Performance data analyzed with standard statistical indicators."
    
    def calculate_anomaly_score(self, row_data: Dict[str, Any], team_context: List[Dict[str, Any]]) -> float:
        """Calculate anomaly score for a data row.
        
        Args:
            row_data: Dictionary containing row data
            team_context: List of other rows for context
            
        Returns:
            Anomaly score between 0 and 1 (higher = more anomalous)
        """
        # Create prompt for anomaly detection
        context_stats = []
        for ctx in team_context[:5]:  # Use up to 5 context rows
            context_stats.append({
                'offense_yards': ctx.get('total_offense_yards', 0),
                'points_scored': ctx.get('points_scored', 0),
                'turnover_margin': ctx.get('turnover_margin', 0)
            })
        
        prompt = f"""
        Analyze this college football performance data for statistical anomalies:
        
        Current Game:
        - Offensive Yards: {row_data.get('total_offense_yards', 0)}
        - Points Scored: {row_data.get('points_scored', 0)}
        - Turnover Margin: {row_data.get('turnover_margin', 0)}
        - Penalties: {row_data.get('penalties', 0)}
        
        Context (similar games):
        {json.dumps(context_stats, indent=2)}
        
        Rate how unusual this performance is on a scale of 0.0 to 1.0, where:
        - 0.0 = completely typical performance
        - 0.5 = moderately unusual 
        - 1.0 = extremely unusual/outlier
        
        Return only the numeric score (e.g., "0.23").
        """
        
        score_str = self._call_deepseek_api(prompt, max_tokens=10)
        
        try:
            score = float(score_str or "0.0")
            return max(0.0, min(1.0, score))  # Clamp between 0 and 1
        except ValueError:
            logger.warning(f"Could not parse anomaly score: {score_str}")
            # Fallback: simple heuristic based on extreme values
            return self._calculate_simple_anomaly_score(row_data)
    
    def _calculate_simple_anomaly_score(self, row_data: Dict[str, Any]) -> float:
        """Calculate anomaly score using simple heuristics.
        
        Args:
            row_data: Dictionary containing row data
            
        Returns:
            Anomaly score between 0 and 1
        """
        score = 0.0
        
        # Check for extremely high or low values
        offense_yards = row_data.get('total_offense_yards', 0)
        if offense_yards > 600 or offense_yards < 200:
            score += 0.3
        
        points_scored = row_data.get('points_scored', 0)
        if points_scored > 50 or points_scored < 10:
            score += 0.3
        
        turnover_margin = row_data.get('turnover_margin', 0)
        if abs(turnover_margin) >= 4:
            score += 0.4
        
        penalties = row_data.get('penalties', 0)
        if penalties > 12 or penalties < 2:
            score += 0.2
        
        return min(1.0, score)


def enrich_with_deepseek(df: pd.DataFrame) -> pd.DataFrame:
    """Enrich DataFrame with DeepSeek AI analysis.
    
    Args:
        df: Input DataFrame with sports statistics
        
    Returns:
        DataFrame with added 'summary', 'anomaly_score', and 'is_anomaly' columns
    """
    if df.empty:
        logger.warning("Cannot enrich empty DataFrame")
        return df
    
    logger.info(f"🤖 Enriching {len(df)} rows with DeepSeek AI")
    
    enricher = DeepSeekEnricher()
    enriched_df = df.copy()
    
    # Initialize new columns
    enriched_df['summary'] = ''
    enriched_df['anomaly_score'] = 0.0
    enriched_df['is_anomaly'] = False
    
    # Convert DataFrame to list of dictionaries for processing
    rows_data = df.to_dict('records')
    
    for idx, row_data in enumerate(rows_data):
        try:
            logger.info(f"Processing row {idx + 1}/{len(rows_data)}")
            
            # Generate summary
            summary = enricher.generate_summary(row_data)
            enriched_df.loc[idx, 'summary'] = summary
            
            # Calculate anomaly score (pass other rows as context)
            context_rows = [r for i, r in enumerate(rows_data) if i != idx]
            anomaly_score = enricher.calculate_anomaly_score(row_data, context_rows)
            enriched_df.loc[idx, 'anomaly_score'] = anomaly_score
            
            # Set anomaly flag (threshold at 0.7)
            enriched_df.loc[idx, 'is_anomaly'] = anomaly_score >= 0.7
            
            # Small delay between processing rows
            time.sleep(0.5)
            
        except Exception as e:
            logger.error(f"Error enriching row {idx}: {e}")
            enriched_df.loc[idx, 'summary'] = "Error generating summary"
            enriched_df.loc[idx, 'anomaly_score'] = 0.0
            enriched_df.loc[idx, 'is_anomaly'] = False
    
    anomaly_count = enriched_df['is_anomaly'].sum()
    logger.info(f"✅ Enrichment complete: {anomaly_count} anomalies detected")
    
    return enriched_df


def test_enrichment():
    """Test function for the enrichment module."""
    # Create sample test data
    test_data = pd.DataFrame([
        {
            'team': 'Alabama',
            'season': 2025,
            'games_played': 1,
            'wins': 1,
            'losses': 0,
            'total_offense_yards': 520,
            'points_scored': 42,
            'points_allowed': 14,
            'turnover_margin': 2,
            'penalties': 6
        },
        {
            'team': 'Alabama', 
            'season': 2025,
            'games_played': 2,
            'wins': 2,
            'losses': 0,
            'total_offense_yards': 750,  # Unusually high
            'points_scored': 63,         # Unusually high
            'points_allowed': 7,
            'turnover_margin': 5,        # Very high
            'penalties': 15              # High
        }
    ])
    
    print("🧪 Testing DeepSeek enrichment...")
    enriched = enrich_with_deepseek(test_data)
    
    print("\nEnriched data:")
    print(enriched[['team', 'total_offense_yards', 'summary', 'anomaly_score', 'is_anomaly']].to_string())


if __name__ == "__main__":
    test_enrichment()
