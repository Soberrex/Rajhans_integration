# test_mongo.py
import os
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, OperationFailure
from pathlib import Path

# Explicitly load the .env file from the current directory
dotenv_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=dotenv_path)

# Retrieve the URI and print a mask to confirm it's loaded
MONGO_URI = os.getenv("MONGO_URI")

if not MONGO_URI:
    print("FATAL: MONGO_URI is not loaded from .env file.")
else:
    # Use a short timeout to prevent endless hanging
    print("Attempting to connect to MongoDB. URI loaded.")
    try:
        # 5 second timeout
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        
        # The next line attempts a command, forcing the connection
        client.admin.command('ping') 
        
        print("\n✅ SUCCESS! MongoDB connection established.")
        print("Your credentials and Atlas network configuration are correct.")
        
        # If successful, close the client
        client.close()
        
    except ConnectionFailure:
        print("\n❌ FAILURE! Connection Timed Out.")
        print("This means the host (cluster0.pznzza8.mongodb.net) is unreachable.")
        print("Check:")
        print("  - Firewall/Antivirus (even with 0.0.0.0/0)")
        print("  - Your internet connectivity")
        
    except OperationFailure:
        print("\n❌ FAILURE! Authentication Failed.")
        print("This means the host was reached, but the username/password is WRONG.")
        
    except Exception as e:
        print(f"\n❌ UNKNOWN ERROR: {e}")