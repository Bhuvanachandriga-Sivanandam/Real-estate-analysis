# Real Estate Market Analysis Pipeline

A production-ready data pipeline that extracts real estate market data from Google Places API, loads it into Snowflake, and performs advanced analytics.

## 🎯 Project Overview

This project demonstrates end-to-end data engineering skills:
- **Data Extraction**: Google Places API integration for real-time property data
- **Data Loading**: Direct pipeline to Snowflake data warehouse
- **Data Transformation**: SQL-based transformations and aggregations
- **Data Analysis**: Market insights and trend analysis

## 📊 What This Does

1. Queries Google Places API for real estate properties in specified locations
2. Loads raw data into Snowflake's staging layer
3. Transforms and cleans data with SQL
4. Creates analytical views for market insights
5. Generates aggregated summaries and key metrics

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Snowflake account with warehouse access
- Google Cloud Project with Places API enabled
- Google Places API key

### Setup

1. **Clone this repository**
   ```bash
   git clone <your-repo-url>
   cd real-estate-analysis
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure credentials** (create a `.env` file)
   ```
   GOOGLE_PLACES_API_KEY=your_api_key_here
   SNOWFLAKE_USER=your_username
   SNOWFLAKE_PASSWORD=your_password
   SNOWFLAKE_ACCOUNT=your_account_id
   SNOWFLAKE_WAREHOUSE=COMPUTE_WH
   ```

4. **Run the pipeline**
   ```bash
   python main.py
   ```

## 📁 Project Structure

```
real-estate-analysis/
├── main.py                 # Main pipeline script
├── requirements.txt        # Python dependencies
├── sql/
│   ├── transformations.sql # SQL transformation scripts
│   └── queries.sql        # Analytical queries
└── README.md              # This file
```

## 📈 Key Metrics Generated

- Average property rating by neighborhood
- Total properties indexed
- Review count analysis
- Geographic distribution
- Market sentiment analysis

## 🔍 Sample Queries

After running the pipeline, explore data with:

```sql
-- Top rated properties
SELECT name, address, rating, review_count
FROM PROPERTIES_CLEANED
ORDER BY rating DESC
LIMIT 10;

-- Market summary
SELECT * FROM PROPERTIES_SUMMARY;

-- Geographic analysis
SELECT 
    name,
    address,
    ROUND(latitude, 2) as lat_zone,
    AVG(rating) as zone_avg_rating
FROM PROPERTIES_CLEANED
GROUP BY ROUND(latitude, 2), name, address
ORDER BY zone_avg_rating DESC;
```

## 🛠 Technologies Used

- **Python**: Data pipeline orchestration
- **Google Places API**: Real estate data source
- **Snowflake**: Cloud data warehouse
- **Pandas**: Data manipulation and transformation
- **SQL**: Data transformation and analysis

## 📊 Data Schema

### Raw Layer (PROPERTIES_RAW)
- `place_id` (string): Unique property identifier
- `name` (string): Property name
- `address` (string): Full address
- `latitude` (float): Geographic latitude
- `longitude` (float): Geographic longitude
- `rating` (float): Average rating (0-5)
- `review_count` (int): Total reviews
- `types` (string): Property categories
- `opening_hours` (boolean): Current status
- `fetched_at` (timestamp): Extraction timestamp

### Cleaned Layer (PROPERTIES_CLEANED)
- Deduplicated and validated records
- Standardized formatting
- Removed null/invalid entries
- Added processed timestamp

### Summary Layer (PROPERTIES_SUMMARY)
- Aggregated metrics
- KPIs and insights
- Daily snapshots

## 🎓 Learning Outcomes

This project demonstrates:
- ✅ API integration and data extraction
- ✅ ETL pipeline development
- ✅ Snowflake data warehouse management
- ✅ SQL transformation and aggregation
- ✅ Python data engineering best practices
- ✅ Git workflow and documentation

## 🔐 Security Notes

- Never commit credentials to git
- Use environment variables for secrets
- Rotate API keys regularly
- Monitor API usage and costs

## 📝 Next Steps

- Add incremental loading (only new data)
- Implement error handling and logging
- Create dbt models for transformations
- Build dashboards with Looker/Tableau
- Schedule pipeline with Airflow

## 💡 Future Enhancements

- [ ] Real estate price prediction model
- [ ] Neighborhood clustering analysis
- [ ] Time-series trend analysis
- [ ] Dashboard visualization
- [ ] ML integration for recommendations

## 📞 Contact & Support

For questions or improvements, feel free to open an issue or submit a pull request.

---

**Happy analyzing!** 🚀