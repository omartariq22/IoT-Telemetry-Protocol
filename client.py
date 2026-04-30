import socket
import struct
import random
import time
import threading
import argparse  # For command-line arguments

# Constants for sensor types
TEMP_SENSOR = 0x01
VOLT_SENSOR = 0x03

# Client (Sensor) - FIXED VERSION
def send_data(device_id, batch_size=1, send_interval=1, heartbeat_interval=5, session_time=None, host='127.0.0.1', port=9999):
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    seq_num = 0
    last_heartbeat_time = time.time()
    last_data_time = time.time()  # NEW: Track last DATA send time
    session_start_time = time.time()

    print(f"Sensor starting: interval={send_interval}s, heartbeat={heartbeat_interval}s")
    
    while True:
        current_time = time.time()
        
        # Check if session time has expired
        if session_time is not None and (current_time - session_start_time) >= session_time:
            print(f"Session time of {session_time} seconds has expired. Terminating program.")
            client_socket.close()
            break
        
        # NEW LOGIC: Check what to send
        should_send_data = (current_time - last_data_time) >= send_interval
        should_send_heartbeat = (current_time - last_heartbeat_time) >= heartbeat_interval
        
        if should_send_data:
            # Send DATA message (priority over heartbeat)
            flags = 0b00000000  # Data message flag
            batch_flag = 0b00000000 if batch_size == 1 else 0b01000000
            
            timestamp = int(current_time)
            payload = bytearray()
            if batch_size > 1:
                payload.extend(struct.pack('!B', batch_size))

            # Generate random sensor readings
            for _ in range(batch_size):
                sensor_type = random.choice([TEMP_SENSOR, VOLT_SENSOR])
                if sensor_type == TEMP_SENSOR:
                    value = random.uniform(-10, 40)
                elif sensor_type == VOLT_SENSOR:
                    value = random.uniform(3.0, 5.0)

                payload.extend(struct.pack('!B', sensor_type))
                payload.extend(struct.pack('!f', value))

            # Pack and send
            header = struct.pack('!HHIB', device_id, seq_num, timestamp, flags | batch_flag)
            message = header + payload
            client_socket.sendto(message, (host, port))

            # FIXED: Added back timestamp and payload
            print(f"Sent DATA: Seq={seq_num}, Timestamp={timestamp}, Payload={payload.hex()}")
            
            # Update timers
            last_data_time = current_time
            last_heartbeat_time = current_time  # Reset heartbeat timer when we send data
            seq_num += 1
            
        elif should_send_heartbeat:
            # Send HEARTBEAT message (only if no data for heartbeat_interval)
            flags = 0b10000000  # Heartbeat flag set
            timestamp = int(current_time)
            message = struct.pack('!HHIB', device_id, seq_num, timestamp, flags)
            client_socket.sendto(message, (host, port))
            
            # FIXED: Added back timestamp
            print(f"Sent HEARTBEAT: Seq={seq_num}, Timestamp={timestamp}")
            
            # Update timers
            last_heartbeat_time = current_time
            seq_num += 1
        
        # Small sleep to prevent CPU hogging
        time.sleep(0.1)

def run_client(device_id, batch_size=1, send_interval=1, heartbeat_interval=5, session_time=None):
    send_data(device_id, batch_size, send_interval, heartbeat_interval, session_time)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='ITTP IoT Sensor Client with configurable intervals')
    parser.add_argument('--interval', type=int, default=1, 
                       help='Reporting interval in seconds (default: 1)')
    parser.add_argument('--batch', type=int, default=3,
                       help='Batch size - readings per packet (default: 3)')
    parser.add_argument('--duration', type=int, default=20,
                       help='Test duration in seconds (default: 20)')
    parser.add_argument('--device', type=int, default=1,
                       help='Device ID (default: 1)')
    
    args = parser.parse_args()
    
    device_id = args.device
    send_interval = args.interval
    batch_size = args.batch
    session_time = args.duration
    heartbeat_interval = 5

    print(f"ITTP Sensor Client Configuration:")
    print(f"  Reporting Interval: {send_interval} seconds")
    print(f"  Batch Size: {batch_size} readings/packet")
    print(f"  Test Duration: {session_time} seconds")
    print(f"  Device ID: {device_id}")
    print("-" * 40)
    
    client_thread = threading.Thread(target=run_client, 
                                     args=(device_id, batch_size, send_interval, 
                                           heartbeat_interval, session_time))
    client_thread.start()