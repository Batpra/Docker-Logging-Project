# log_exporter.py
import os
import mysql.connector
from datetime import datetime, timedelta, timezone
from collections import defaultdict
import json
import requests
import logging

BASE_LOKI = os.environ.get("LOKI_URL", "http://loki:3100")
LOGS_FROM_HOURS = int(os.environ.get("LOGS_FROM_HOURS", "24"))

def export_logs_to_mysql_and_delete():
    """Export logs from Loki to MySQL and delete them from Loki"""
    try:
        # === Configurable Settings ===
        LOKI_URL = BASE_LOKI+"/loki/api/v1/query_range"
        DELETE_URL = BASE_LOKI+"/loki/api/v1/delete"
        
        # ... (rest of your export and delete code here) ...
        
        # Get logs from last 24 hours instead of fixed time
        now = datetime.now(timezone.utc)
        start = now - timedelta(hours=LOGS_FROM_HOURS)
        
        params = {
            "query": '{container=~".+"}',
            "start": str(int(start.timestamp() )),
            "end": str(int(now.timestamp() )),
            "limit": 5000,  # Increased limit
            "direction": "forward"
        }
        
        # === Fetch logs from Loki ===
        response = requests.get(LOKI_URL, params=params, timeout=30)
        
        if response.status_code != 200:
            logging.error(f"Failed to fetch logs from Loki: {response.status_code}")
            return False
        
        loki_response = response.json()
        logging.info("Successfully fetched logs from Loki.")
        
        # === MySQL Connection (use environment variables) ===
        conn = mysql.connector.connect(
            host=os.environ.get("MYSQL_HOST", "docker.host.internal"),  # Use container name
            user=os.environ.get("MYSQL_USER","root"),
            password=os.environ.get("MYSQL_PASSWORD", "toor"),
            database=os.environ.get("MYSQL_DATABASE","loki_logs_db")
        )
        cursor = conn.cursor()
        
        # === Create table if not exists ===
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS logs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                log_id VARCHAR(100) UNIQUE,
                timestamp DATETIME,
                message TEXT,
                container VARCHAR(100),
                profile VARCHAR(50),
                service VARCHAR(50),
                category VARCHAR(50),
                environment VARCHAR(50),
                labels JSON
            )
        """)
        
        # === Process and insert logs ===
        log_counter = defaultdict(int)
        log_count = 0
        
        for stream_data in loki_response["data"]["result"]:
            stream = stream_data["stream"]
            values = stream_data["values"]
            
            # Extract labels
            container = stream.get("container", "").lstrip("/")
            profile = stream.get("profile", "")
            service = stream.get("service", "")
            category = stream.get("category", "")
            environment = stream.get("environment", "")
            
            # Clean labels for JSON storage
            safe_labels = {k: v for k, v in stream.items() 
                          if isinstance(k, str) and isinstance(v, (str, int, float, bool, type(None)))}
            label_json = json.dumps(safe_labels)
            
            for ts_ns, message in values:
                if not message.strip():
                    continue
                
                # Convert timestamp
                ts = datetime.fromtimestamp(int(ts_ns) / 1e9)
                ts_str = ts.strftime('%Y%m%dT%H%M%SZ')
                
                # Generate unique log_id
                key = f"{ts_str}_{container}"
                log_counter[key] += 1
                index_str = f"{log_counter[key]:03d}"
                log_id = f"{ts_str}_{container}_{index_str}"
                
                # Insert log
                cursor.execute("""
                    INSERT IGNORE INTO logs (
                        log_id, timestamp, message, container, profile, service,
                        category, environment, labels
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    log_id, ts, message, container, profile,
                    service, category, environment, label_json
                ))
                log_count += 1
        
        # === Commit to MySQL ===
        conn.commit()
        cursor.close()
        conn.close()
        
        logging.info(f"Successfully inserted {log_count} logs into MySQL")
        
        # === Delete logs from Loki ===
        delete_params = {
            "query": '{container=~".+"}',
            "start": str(0),
            "end": str(int(now.timestamp()))
        }
        
        delete_response = requests.post(DELETE_URL, params=delete_params, timeout=30)
        if delete_response.status_code == 204:
            logging.info("Successfully deleted logs from Loki")
            logging.info(f"{delete_response}")
        else:
            logging.warning(f"Failed to delete logs from Loki: {delete_response.status_code}")
        
        return True
        
    except Exception as e:
        logging.error(f"Error during log export: {e}")
        return False

