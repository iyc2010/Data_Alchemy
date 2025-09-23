# Before/After Data Transformation Examples

This document shows examples of how raw sports data is transformed and enriched through the pipeline.

## Raw Data (Before Enrichment)

### API Source Data
```csv
team,season,week,games_played,wins,losses,total_offense_yards,total_defense_yards_allowed,passing_yards,rushing_yards,points_scored,points_allowed,turnover_margin,penalties,penalty_yards,third_down_conversion_pct,red_zone_conversion_pct,data_source
Alabama,2025,1,1,1,0,520,285,320,200,42,14,2,6,45,0.45,0.85,api
Alabama,2025,2,2,2,0,750,180,480,270,63,7,5,15,125,0.38,0.90,api
Georgia,2025,1,1,1,0,445,310,275,170,28,21,0,8,65,0.42,0.75,api
```

### ESPN Scraped Data
```csv
team,season,total_yards_per_game,passing_yards_per_game,rushing_yards_per_game,points_per_game,turnovers_per_game,data_source
Alabama,2025,425.5,275.2,150.3,32.1,1.2,espn
Georgia,2025,398.7,255.8,142.9,29.8,1.8,espn
```

## Transformed Data (After Cleaning)

### Combined and Cleaned Dataset
```csv
team,season,week,games_played,wins,losses,total_offense_yards,total_defense_yards_allowed,passing_yards,rushing_yards,points_scored,points_allowed,turnover_margin,penalties,penalty_yards,third_down_conversion_pct,red_zone_conversion_pct,data_source,processed_at,pipeline_version
alabama,2025,1,1,1,0,520,285,320,200,42,14,2,6,45,0.45,0.85,api,2025-09-22T14:30:15,1.0
alabama,2025,2,2,2,0,750,180,480,270,63,7,5,15,125,0.38,0.90,api,2025-09-22T14:30:15,1.0
georgia,2025,1,1,1,0,445,310,275,170,28,21,0,8,65,0.42,0.75,api,2025-09-22T14:30:15,1.0
```

### Transformation Changes Applied
1. **Column Normalization**: Team names converted to lowercase
2. **Missing Value Handling**: Filled empty `games_played` with 0
3. **Data Type Conversion**: Numeric columns parsed as float/int
4. **Duplicate Removal**: No duplicates found in this example
5. **Metadata Addition**: Added `processed_at` timestamp and `pipeline_version`

## Enriched Data (After AI Enhancement)

### Final Output with AI Insights
```csv
team,season,week,games_played,wins,losses,total_offense_yards,total_defense_yards_allowed,passing_yards,rushing_yards,points_scored,points_allowed,turnover_margin,penalties,penalty_yards,third_down_conversion_pct,red_zone_conversion_pct,data_source,processed_at,pipeline_version,summary,anomaly_score,is_anomaly
alabama,2025,1,1,1,0,520,285,320,200,42,14,2,6,45,0.45,0.85,api,2025-09-22T14:30:15,1.0,"Alabama demonstrates elite offensive efficiency with 520 yards and strong ball security, evidenced by a +2 turnover margin.",0.25,false
alabama,2025,2,2,2,0,750,180,480,270,63,7,5,15,125,0.38,0.90,api,2025-09-22T14:30:15,1.0,"Explosive offensive performance with 750 yards and 63 points represents dominant execution despite penalty issues.",0.85,true
georgia,2025,1,1,1,0,445,310,275,170,28,21,0,8,65,0.42,0.75,api,2025-09-22T14:30:15,1.0,"Solid but unspectacular performance with balanced offensive attack, though defensive concerns emerge.",0.15,false
```

### AI Enhancement Details

#### Row 1: Alabama Week 1
- **Summary**: Generated insight highlighting offensive efficiency and ball security
- **Anomaly Score**: 0.25 (normal performance)
- **Is Anomaly**: False (below 0.7 threshold)
- **Reasoning**: Good stats but within typical ranges for elite teams

#### Row 2: Alabama Week 2  
- **Summary**: Emphasizes explosive nature while noting penalty concerns
- **Anomaly Score**: 0.85 (highly unusual)
- **Is Anomaly**: True (above 0.7 threshold)
- **Reasoning**: 750 yards and 63 points are exceptional; 15 penalties also high

#### Row 3: Georgia Week 1
- **Summary**: Balanced view noting strengths and weaknesses
- **Anomaly Score**: 0.15 (very normal)
- **Is Anomaly**: False
- **Reasoning**: Statistics are typical for solid college football performance

## Anomaly Detection Examples

### High Anomaly Score Factors

**Alabama Week 2 (Score: 0.85)**
- ✅ **Offensive Explosion**: 750 yards (typical range: 300-550)
- ✅ **High Scoring**: 63 points (typical range: 14-45)
- ✅ **Exceptional Turnover Margin**: +5 (typical range: -2 to +3)
- ✅ **Penalty Issues**: 15 penalties (typical range: 4-10)

### Normal Performance Patterns

**Georgia Week 1 (Score: 0.15)**
- ✅ **Balanced Offense**: 445 yards (within normal range)
- ✅ **Typical Scoring**: 28 points (average performance)
- ✅ **Even Turnovers**: 0 margin (neutral game)
- ✅ **Standard Penalties**: 8 penalties (acceptable level)

## Summary Generation Examples

### Performance Patterns in AI Summaries

1. **Elite Performance**: 
   - "Demonstrates elite offensive efficiency"
   - "Strong ball security evidenced by turnover margin"

2. **Explosive Games**:
   - "Explosive offensive performance" 
   - "Dominant execution despite penalty issues"

3. **Balanced Analysis**:
   - "Solid but unspectacular performance"
   - "Defensive concerns emerge"

### Key Metrics Highlighted
- **Offensive Yards**: Total production and efficiency
- **Scoring**: Points scored relative to yards gained  
- **Turnovers**: Ball security and field position impact
- **Penalties**: Discipline and execution quality
- **Context**: Comparison to team's typical performance

## Data Quality Improvements

### Before Pipeline
- **Inconsistent Formats**: Mixed case team names, varied column names
- **Missing Values**: Gaps in statistical data
- **No Context**: Raw numbers without interpretation
- **Scattered Sources**: API and web data in separate formats

### After Pipeline  
- **Standardized Format**: Consistent naming and structure
- **Complete Records**: Filled missing values with appropriate defaults
- **AI Insights**: Human-readable summaries and anomaly flags
- **Unified Dataset**: Combined multi-source data with metadata

## File Output Examples

### Raw Data File
```
data/raw/alabama_2025_week_1_raw_20250922_143015.csv
```

### Enriched Data File  
```
data/enriched/alabama_2025_week_1_enriched_20250922_143025.csv
```

### Content Comparison
- **Raw File**: 8 columns, basic statistics only
- **Enriched File**: 11 columns, includes AI-generated insights
- **Size Increase**: ~30% larger due to summary text and scores
- **Value Addition**: Significant enhancement in interpretability and utility

## Use Case Applications

### Analytics Dashboard
- **Raw Data**: Feeds statistical visualizations and comparisons
- **Enriched Data**: Powers narrative insights and anomaly alerts

### Scouting Reports
- **AI Summaries**: Quick performance overviews for coaches
- **Anomaly Flags**: Highlight games requiring deeper analysis

### Performance Monitoring
- **Trend Analysis**: Track anomaly scores over time
- **Pattern Recognition**: Identify consistent vs irregular performance