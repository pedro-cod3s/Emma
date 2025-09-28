# db/client.py
import os
import weaviate
from dotenv import load_dotenv

# Load environment variables
load_dotenv("key.env")

def connect():
    """Connect to Weaviate database"""
    try:
        url = os.getenv("WEAVIATE_URL")
        api_key = os.getenv("WEAVIATE_API_KEY")
        
        if not url or not api_key:
            raise ValueError("WEAVIATE_URL and WEAVIATE_API_KEY must be set in key.env")
        
        # Use Weaviate v3 API
        client = weaviate.Client(
            url=url,
            auth_client_secret=weaviate.AuthApiKey(api_key=api_key),
            additional_headers={
                "X-OpenAI-Api-Key": os.getenv("OPENAI_API_KEY")
            }
        )
        
        print("Connected to Weaviate successfully")
        return client
            
    except Exception as e:
        print(f"Database connection error: {e}")
        raise

if __name__ == "__main__":
    # Test connection
    try:
        client = connect()
        print("Database connection test successful")
        client.close()
    except Exception as e:
        print(f"Database connection test failed: {e}")