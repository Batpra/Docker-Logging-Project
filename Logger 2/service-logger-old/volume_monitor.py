import os
import subprocess
import time
from apscheduler.schedulers.background import BackgroundScheduler
import logging
from log_exporter import export_logs_to_mysql_and_delete  # Import the function


# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class VolumeMonitor:
    def __init__(self, path='/data', threshold_bytes=10*1024*1024):  # default 10MB threshold
        self.path = path
        self.threshold_bytes = threshold_bytes

    def get_volume_size(self):
        """Get volume size using du -sb /data | cut -f1 command"""
        try:
            # Run du -sb /data
            du_process = subprocess.Popen(['du', '-sb', self.path], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            cut_process = subprocess.Popen(['cut', '-f1'], stdin=du_process.stdout, stdout=subprocess.PIPE, text=True)
            du_process.stdout.close()  # Allow du_process to receive a SIGPIPE if cut_process exits
            
            output, error = cut_process.communicate()
            
            if cut_process.returncode == 0:
                size_bytes = int(output.strip())
                logging.info(f"Volume size of {self.path}: {size_bytes} bytes ({self.format_size(size_bytes)})")
                return size_bytes
            else:
                logging.error(f"Error getting volume size: {error}")
                return None
                
        except Exception as e:
            logging.error(f"Error getting volume size: {e}")
            return None

    def format_size(self, size_bytes):
        """Convert bytes to human readable format"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.2f} KB"
        elif size_bytes < 1024 * 1024 * 1024:
            return f"{size_bytes / (1024 * 1024):.2f} MB"
        else:
            return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"

    def check_threshold_and_run(self):
        """Check if volume size exceeds threshold and run action if needed"""
        size = self.get_volume_size()
        if size is not None:
            if size > self.threshold_bytes:
                logging.info(f"Threshold exceeded: {self.format_size(size)} > {self.format_size(self.threshold_bytes)}")
                self.run_after_threshold()
            else:
                logging.info(f"Threshold not exceeded: {self.format_size(size)} <= {self.format_size(self.threshold_bytes)}")
        else:
            logging.error("Failed to get volume size")

    def run_after_threshold(self):
        """Placeholder for user code to run after threshold is exceeded"""
        logging.info("Running user-defined code after threshold exceeded.")
        
        # TODO: Add your code here
        # This is where you would:
        # 1. Export logs from Loki to MySQL
        # 2. Delete logs from Loki
        # 3. Any other cleanup tasks
        success = export_logs_to_mysql_and_delete()
        
        if success:
            logging.info("Export and deletion completed successfully.")
        else:
            logging.error("Export and deletion failed.")

        
        pass


def main():
    # Configure threshold (default 1GB, adjust as needed)
    threshold_mb = int(os.environ.get("THRESHOLD_MB", "20"))     # Change this to your desired threshold in MB
    threshold_bytes = int(threshold_mb * 1024 * 1024)
    CHECK_INTERVAL_MINUTES = float(os.environ.get("CHECK_INTERVAL_MINUTES", "3"))
    
    monitor = VolumeMonitor(path=os.environ.get("MOUNT_POINT", '/data'), threshold_bytes=threshold_bytes)
    scheduler = BackgroundScheduler()
    
    # Schedule the check every 3 minutes
    scheduler.add_job(monitor.check_threshold_and_run, 'interval', minutes=CHECK_INTERVAL_MINUTES)
    scheduler.start()

    logging.info(f"Started volume size monitoring every {CHECK_INTERVAL_MINUTES} minute(s).")
    logging.info(f"Monitoring path: /data")
    logging.info(f"Threshold: {monitor.format_size(threshold_bytes)}")

    try:
        # Keep the script running
        while True:
            time.sleep(60)
    except (KeyboardInterrupt, SystemExit):
        logging.info("Shutting down scheduler...")
        scheduler.shutdown()


if __name__ == '__main__':
    main()
