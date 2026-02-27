import json
import requests
from datetime import datetime
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas
import pandas as pd

# Configuration
GOOGLE_PLACES_API_KEY = "AIzaSyALquWRbpfnuQG9UiIS25Q8OXiJBCgwGac"  # Replace with your API key
SNOWFLAKE_USER = "BHUVANACHANDRIGA"
SNOWFLAKE_PASSWORD = "Sairamgurumuruga5"  # Replace with your password
SNOWFLAKE_ACCOUNT = "CB29277"
SNOWFLAKE_WAREHOUSE = "COMPUTE_WH"
SNOWFLAKE_DATABASE = "REAL_ESTATE_DB"
SNOWFLAKE_SCHEMA = "RAW"

class RealEstateDataPipeline:
    def __init__(self):
        self.conn = None
        self.api_key = GOOGLE_PLACES_API_KEY
        self.properties = []
    
    def connect_snowflake(self):
        """Connect to Snowflake"""
        try:
            self.conn = snowflake.connector.connect(
                user=SNOWFLAKE_USER,
                password=SNOWFLAKE_PASSWORD,
                account=SNOWFLAKE_ACCOUNT,
                warehouse=SNOWFLAKE_WAREHOUSE
            )
            print("✅ Connected to Snowflake")
        except Exception as e:
            print(f"❌ Snowflake connection failed: {e}")
            raise
    
    def create_schema(self):
        """Create database and schema if they don't exist"""
        cursor = self.conn.cursor()
        try:
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {SNOWFLAKE_DATABASE}")
            cursor.execute(f"USE DATABASE {SNOWFLAKE_DATABASE}")
            cursor.execute(f"CREATE SCHEMA IF NOT EXISTS {SNOWFLAKE_SCHEMA}")
            print("✅ Database and schema created")
        except Exception as e:
            print(f"❌ Schema creation failed: {e}")
        finally:
            cursor.close()
    
    def fetch_real_estate_data(self, location="New York, NY", search_query="real estate agent"):
        """Fetch real estate data from Google Places API"""
        try:
            url = "https://maps.googleapis.com/maps/api/place/textsearch/json"
            
            params = {
                "query": search_query,
                "location": location,
                "key": self.api_key,
                "type": "real_estate_agency"
            }
            
            response = requests.get(url, params=params)
            data = response.json()
            
            if data['status'] == 'OK':
                for place in data['results'][:20]:  # Limit to 20 for demo
                    property_data = {
                        'place_id': place.get('place_id'),
                        'name': place.get('name'),
                        'address': place.get('formatted_address'),
                        'latitude': place['geometry']['location'].get('lat'),
                        'longitude': place['geometry']['location'].get('lng'),
                        'rating': place.get('rating', 0),
                        'review_count': place.get('user_ratings_total', 0),
                        'types': ','.join(place.get('types', [])),
                        'opening_hours': place.get('opening_hours', {}).get('open_now', None),
                        'fetched_at': datetime.now()
                    }
                    self.properties.append(property_data)
                
                print(f"✅ Fetched {len(self.properties)} properties")
                return True
            else:
                print(f"❌ API Error: {data['status']}")
                return False
        except Exception as e:
            print(f"❌ API fetch failed: {e}")
            return False
    
    def load_to_snowflake(self):
        """Load data to Snowflake"""
        if not self.properties:
            print("❌ No data to load")
            return False
        
        try:
            df = pd.DataFrame(self.properties)
            
            # Write to Snowflake
            write_pandas(
                self.conn,
                df,
                "PROPERTIES_RAW",
                database=SNOWFLAKE_DATABASE,
                schema=SNOWFLAKE_SCHEMA,
                auto_create_table=True,
                overwrite=False
            )
            
            print(f"✅ Loaded {len(df)} rows to Snowflake")
            return True
        except Exception as e:
            print(f"❌ Load failed: {e}")
            return False
    
    def run_transformations(self):
        """Run SQL transformations"""
        cursor = self.conn.cursor()
        
        sql_script = f"""
        USE DATABASE {SNOWFLAKE_DATABASE};
        USE SCHEMA {SNOWFLAKE_SCHEMA};
        
        -- Create cleaned table
        CREATE OR REPLACE TABLE PROPERTIES_CLEANED AS
        SELECT 
            place_id,
            name,
            address,
            latitude,
            longitude,
            rating,
            review_count,
            CASE WHEN opening_hours = 'true' THEN 'Open' ELSE 'Closed' END as status,
            fetched_at,
            CURRENT_TIMESTAMP() as processed_at
        FROM PROPERTIES_RAW
        WHERE address IS NOT NULL AND rating IS NOT NULL;
        
        -- Create aggregation table
        CREATE OR REPLACE TABLE PROPERTIES_SUMMARY AS
        SELECT 
            COUNT(*) as total_properties,
            AVG(rating) as avg_rating,
            MAX(rating) as max_rating,
            MIN(rating) as min_rating,
            AVG(review_count) as avg_reviews,
            CURRENT_DATE() as summary_date
        FROM PROPERTIES_CLEANED;
        """
        
        try:
            for statement in sql_script.split(';'):
                if statement.strip():
                    cursor.execute(statement)
            print("✅ Transformations completed")
        except Exception as e:
            print(f"❌ Transformation failed: {e}")
        finally:
            cursor.close()
    
    def close(self):
        """Close Snowflake connection"""
        if self.conn:
            self.conn.close()
            print("✅ Snowflake connection closed")

def main():
    pipeline = RealEstateDataPipeline()
    
    try:
        pipeline.connect_snowflake()
        pipeline.create_schema()
        pipeline.fetch_real_estate_data(location="New York, NY")
        pipeline.load_to_snowflake()
        pipeline.run_transformations()
        print("\n✅ Pipeline completed successfully!")
    except Exception as e:
        print(f"\n❌ Pipeline failed: {e}")
    finally:
        pipeline.close()

if __name__ == "__main__":
    main()