import requests
import sys
from datetime import datetime

URL = "https://localhost:8443"
TIMEOUT = 5
CERTIFICATE = "tls/tls.crt"


def check_application():
    print("\n===== APPLICATION HEALTH REPORT =====")
    print("Time:", datetime.now())
    print("URL:", URL)

    try:
        response = requests.get(
            URL,
            timeout=TIMEOUT,
            verify=CERTIFICATE
        )

        print("HTTP Status Code:", response.status_code)
        print("Response Time:", response.elapsed.total_seconds(), "seconds")

        if 200 <= response.status_code < 300:
            print("STATUS: Application is UP")
            return 0

        print("ALERT: Application is DOWN")

    except requests.exceptions.Timeout:
        print("ALERT: Application response timed out")

    except requests.exceptions.SSLError:
        print("ALERT: TLS certificate verification failed")

    except requests.exceptions.ConnectionError:
        print("ALERT: Application is DOWN - Connection failed")

    except requests.exceptions.RequestException as error:
        print("ALERT:", error)

    except OSError as error:
        print("Certificate configuration error:", error)
        return 2

    return 1


if __name__ == "__main__":
    sys.exit(check_application())
