# DeepSeek AI Usage Guide

This document explains how the pipeline uses DeepSeek AI for data enrichment, including the specific prompts and templates used.

## Overview

The DeepSeek AI integration adds two key enhancements to raw sports data:
1. **Summary Generation**: Human-readable insights from statistics
2. **Anomaly Detection**: Identification of unusual performance patterns

## API Configuration

### Authentication
```python
# Environment variable required
DEEPSEEK_API_KEY=your_api_key_here

# API endpoint
https://api.deepseek.com/v1/chat/completions
```

### Request Format
```json
{
  "model": "deepseek-chat",
  "messages": [
    {"role": "system", "content": "System prompt"},
    {"role": "user", "content": "User prompt with data"}
  ],
  "max_tokens": 150,
  "temperature": 0.7
}
```

## Prompt Templates

### 1. Summary Generation Template

**Purpose**: Generate concise, insightful summaries of team performance

**System Prompt**:
```
You are a sports analytics expert. Provide concise, accurate insights about college football statistics.
```

**User Prompt Template**:
```
Analyze the following college football statistics and provide a concise 1-2 sentence summary:

Team: {team_name}
Season: {season_year}
Games Played: {games_played}
Wins/Losses: {wins}/{losses}
Total Offense: {offense_yards} yards
Points Scored: {points_scored}
Points Allowed: {points_allowed}
Turnover Margin: {turnover_margin}

Focus on key performance indicators and overall team strength. Be specific and insightful.
```

**Example Input**:
```
Analyze the following college football statistics and provide a concise 1-2 sentence summary:

Team: Alabama
Season: 2025
Games Played: 3
Wins/Losses: 3/0
Total Offense: 520 yards
Points Scored: 42
Points Allowed: 14
Turnover Margin: 2

Focus on key performance indicators and overall team strength. Be specific and insightful.
```

**Example Output**:
```
Alabama demonstrates elite offensive efficiency with 520 yards per game and strong ball security, evidenced by a +2 turnover margin. Their balanced attack and stingy defense allowing just 14 points shows championship-caliber performance through the early season.
```

### 2. Anomaly Detection Template

**Purpose**: Identify statistically unusual performances

**System Prompt**:
```
You are a sports analytics expert. Provide concise, accurate insights about college football statistics.
```

**User Prompt Template**:
```
Analyze this college football performance data for statistical anomalies:

Current Game:
- Offensive Yards: {offense_yards}
- Points Scored: {points_scored}
- Turnover Margin: {turnover_margin}
- Penalties: {penalties}

Context (similar games):
{context_data_json}

Rate how unusual this performance is on a scale of 0.0 to 1.0, where:
- 0.0 = completely typical performance
- 0.5 = moderately unusual 
- 1.0 = extremely unusual/outlier

Return only the numeric score (e.g., "0.23").
```

**Example Input**:
```
Analyze this college football performance data for statistical anomalies:

Current Game:
- Offensive Yards: 750
- Points Scored: 63
- Turnover Margin: 5
- Penalties: 15

Context (similar games):
[
  {"offense_yards": 420, "points_scored": 28, "turnover_margin": 1},
  {"offense_yards": 385, "points_scored": 21, "turnover_margin": 0},
  {"offense_yards": 445, "points_scored": 35, "turnover_margin": 2}
]

Rate how unusual this performance is on a scale of 0.0 to 1.0, where:
- 0.0 = completely typical performance  
- 0.5 = moderately unusual
- 1.0 = extremely unusual/outlier

Return only the numeric score (e.g., "0.23").
```

**Example Output**:
```
0.85
```

## Implementation Details

### Rate Limiting
- Minimum 1 second between API requests
- Exponential backoff for failed requests
- Graceful degradation to mock responses

### Error Handling
```python
try:
    response = self.session.post(url, json=payload, timeout=30)
    response.raise_for_status()
    return result['choices'][0]['message']['content'].strip()
except requests.exceptions.RequestException as e:
    logger.error(f"DeepSeek API request failed: {e}")
    return self._generate_mock_response(prompt)
```

### Mock Responses
When API is unavailable, the system provides fallback responses:

**Summary Mock**:
```python
"Strong offensive performance with balanced attack, showing consistent improvement throughout the season."
```

**Anomaly Score Mock**:
```python
"0.23"  # Conservative anomaly score
```

## Anomaly Score Interpretation

| Score Range | Interpretation | Action |
|-------------|----------------|---------|
| 0.0 - 0.3 | Typical performance | Normal analysis |
| 0.3 - 0.7 | Moderately unusual | Worth noting |
| 0.7 - 1.0 | Highly anomalous | Flagged for review |

### Anomaly Factors

The AI considers these factors when scoring anomalies:

1. **Offensive Output**
   - Extremely high (>600 yards) or low (<200 yards)
   - Context: Historical team averages

2. **Scoring Efficiency**  
   - Explosive games (>50 points) or struggles (<10 points)
   - Points per yard efficiency

3. **Turnover Impact**
   - High turnover margins (±4 or more)
   - Context: Team's typical ball security

4. **Penalty Patterns**
   - Excessive penalties (>12) or unusually clean (≤2)
   - Impact on game flow

5. **Historical Context**
   - Comparison to team's recent performance
   - League-wide statistical norms

## Best Practices

### Prompt Engineering
1. **Be Specific**: Include exact statistical values
2. **Provide Context**: Add comparison data when available  
3. **Clear Instructions**: Specify desired output format
4. **Consistent Format**: Use standardized templates

### Response Processing
1. **Validate Outputs**: Check for expected format
2. **Handle Errors**: Always have fallback responses
3. **Parse Carefully**: Extract numeric values safely
4. **Log Issues**: Track API failures for debugging

### Performance Optimization
1. **Batch Processing**: Group similar requests when possible
2. **Cache Results**: Store responses to avoid repeat calls
3. **Rate Limiting**: Respect API usage limits
4. **Timeout Handling**: Set reasonable request timeouts

## Testing

### Manual Testing
```python
# Test summary generation
python -c "
from deepseek_enrichment import DeepSeekEnricher
enricher = DeepSeekEnricher()
test_data = {'team': 'Alabama', 'total_offense_yards': 520, 'points_scored': 42}
print(enricher.generate_summary(test_data))
"
```

### Integration Testing
```bash
# Test with dry-run (uses mock responses)
python main.py --team "Test" --season 2025 --dry-run

# Test with real API (requires key)
python deepseek_enrichment.py
```

## Monitoring

### Key Metrics
- API response times
- Success/failure rates  
- Anomaly detection accuracy
- Summary quality feedback

### Logging
```python
logger.info(f"🤖 Enriching {len(df)} rows with DeepSeek AI")
logger.error(f"DeepSeek API request failed: {e}")
logger.warning("No API key available, returning mock response")
```

## Cost Management

### Token Usage
- **Summary**: ~100 tokens per request
- **Anomaly**: ~50 tokens per request
- **Context**: Additional tokens for historical data

### Optimization Strategies
1. Batch multiple rows when possible
2. Use concise prompts without losing clarity
3. Implement caching for repeated queries
4. Monitor daily usage limits

## Future Enhancements

### Potential Improvements
1. **Advanced Anomaly Detection**: Multi-dimensional analysis
2. **Performance Prediction**: Future game outcome modeling
3. **Trend Analysis**: Season-long performance patterns
4. **Comparative Analytics**: Cross-team benchmarking

### Prompt Refinements
1. **Dynamic Context**: Adjust context size based on data availability
2. **Sport-Specific**: Customize prompts for different sports
3. **Confidence Scores**: Add uncertainty quantification
4. **Multi-Language**: Support for different analysis languages