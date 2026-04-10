import psutil
import csv
import time
import os
import traceback

FILE = os.path.join("data", "system_metrics.csv")

def system_logger():
    try:
        # Create data directory if it doesn't exist
        os.makedirs("data", exist_ok=True)
        
        if not os.path.exists(FILE):
            with open(FILE, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["cpu", "memory", "disk", "network"])
            print("✅ Created new system_metrics.csv file")

        while True:
            try:
                cpu = psutil.cpu_percent()
                memory = psutil.virtual_memory().percent
                disk = psutil.disk_usage('C:\\').percent
                network = psutil.net_io_counters().bytes_sent

                with open(FILE, "a", newline="") as f:
                    writer = csv.writer(f)
                    writer.writerow([cpu, memory, disk, network])

                print(f"📊 Logged: CPU={cpu}%, Memory={memory}%")
                time.sleep(2)
                
            except psutil.Error as e:
                print(f"⚠️  PSUtil error while collecting metrics: {str(e)}")
                time.sleep(5)
            except IOError as e:
                print(f"⚠️  File I/O error while logging data: {str(e)}")
                time.sleep(5)
            except Exception as e:
                print(f"❌ Unexpected error in system_logger: {type(e).__name__} - {str(e)}")
                traceback.print_exc()
                time.sleep(5)
                
    except Exception as e:
        print(f"❌ CRITICAL ERROR in system_logger initialization: {type(e).__name__} - {str(e)}")
        traceback.print_exc()
        raise


# ✅ THIS FIXES YOUR ISSUE
if __name__ == "__main__":
    print("📊 Starting system logger...")
    system_logger()                                                                                                                                                                                                        