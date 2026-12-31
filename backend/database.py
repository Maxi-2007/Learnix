
import mysql.connector
from dotenv import load_dotenv
import os

load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def get_db_connection():
    ca_path = os.path.join(BASE_DIR, os.getenv("DB_SSL_CA", "certs/isrgrootx1.pem"))

    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", 4000)),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        ssl_ca=ca_path,
        ssl_verify_cert=True,
        ssl_verify_identity=True
    )

    return connection
