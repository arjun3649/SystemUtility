import logging
import requests
import time
import os
import argparse
from .systemutils import get_system_health_data

def send_data(backend_url: str):
    health_data = get_system_health_data()
    logging.info("System health check complete. Sending results to backend.")

    try:
        response = requests.post(backend_url, json=health_data)
        response.raise_for_status()
        logging.info(f"Data sent successfully. Response: {response.json()}")
    except requests.exceptions.RequestException as e:
        logging.error(f"Failed to send data to backend: {e}")

def main():
    parser = argparse.ArgumentParser(description="System Utils Client Daemon")
    parser.add_argument("--interval", type=int, default=int(os.getenv("SYSTEMUTILS_INTERVAL", 1800)),
                        help="Interval between health checks in seconds (default: 1800 = 30 mins)")
    parser.add_argument("--backend", type=str, default=os.getenv("SYSTEMUTILS_BACKEND", "http://localhost:8000/api/health-check"),
                        help="Backend URL (default: http://localhost:8000/api/health-check)")
    args = parser.parse_args()

    interval = max(900, min(3600, args.interval))  # clamp between 15–60 min
    backend_url = args.backend

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler("systemutils-client.log"),
            logging.StreamHandler()
        ]
    )

    logging.info(f"Daemon started. Sending data every {interval//60} minutes.")
    logging.info(f"Backend URL: {backend_url}")

    while True:
        send_data(backend_url)
        logging.info(f"Sleeping for {interval//60} minutes...")
        time.sleep(interval)

if __name__ == "__main__":
    main()
