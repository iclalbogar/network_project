import ntplib #Network Time Protocol client librar
import socket
from datetime import datetime, timezone

def get_sntp_time_and_compare(server="pool.ntp.org", timeout=5):#get time from NTP server and compare with local time
    client = ntplib.NTPClient()
    try:
        resp = client.request(server, version=3, timeout=timeout)
        # resp.tx_time is the server transmit timestamp in seconds since epoch
        network_time = datetime.fromtimestamp(resp.tx_time, tz=timezone.utc)
        local_time = datetime.now(timezone.utc)

        # ntplib also provides an 'offset' computed during the exchange
        offset = getattr(resp, "offset", None)
        time_difference = network_time - local_time

        result_lines = [
            f"NTP Server:          {server}",
            f"Server Time (UTC):   {network_time.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]}",
            f"Local Time (UTC):    {local_time.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]}",
            f"Computed Difference: {time_difference}",
            f"Client Offset (s):   {offset}",
            f"Leap Indicator:      {resp.leap}",
            f"Stratum:             {resp.stratum}",
            f"Reference ID:        {resp.ref_id}",
        ]
        return "\n".join(result_lines)

    except (ntplib.NTPException, socket.gaierror, socket.timeout) as e:
        return f"Network/NTP error contacting {server}: {e}"
    except Exception as e:
        return f"Unexpected error contacting {server}: {e}"

# test function
def main():
    print(" Testing SNTP client against pool.ntp.org")
    print(get_sntp_time_and_compare())
    print("Test Complete!!")

if __name__ == "__main__":
    main()