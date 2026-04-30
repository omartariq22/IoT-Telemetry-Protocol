import struct
import socket
import threading
import queue
import os
import signal
import sys
from time import time

# -------------------------------
# ITTP Server Configuration
# -------------------------------
JITTER_TIMEOUT_SECONDS = 5.0
LOG_FILENAME = "ittp_server_log.csv"
LOG_QUEUE_MAX_SIZE = 1000

# -------------------------------
# ITTP Packet Formats
# -------------------------------
header_format = "!HHIB"
header_size = struct.calcsize(header_format)
payload_format = "!Bf"
payload_size = struct.calcsize(payload_format)


# -------------------------------
# Helper Functions
# -------------------------------
def unpack_ittp_header(data):
    """Unpacks the ITTP header."""
    if len(data) < header_size:
        raise ValueError("Data too short for ITTP header")
    dev_id, seq, ts, flags = struct.unpack(header_format, data)
    return dev_id, seq, ts, flags


def parse_header_flags(flags):
    """Parses the flags byte for message type and batch status."""
    msg_type = "HEARTBEAT" if (flags >> 7) & 0x1 else "DATA"
    is_batch = bool((flags >> 6) & 0x1)
    return msg_type, is_batch


def parse_payload(data, is_batch, msg_type):
    """Parses the ITTP payload data."""
    if len(data) < 1:
        raise ValueError("Corrupted payload")

    if is_batch:
        num_readings = data[0]
        expected_len = 1 + num_readings * payload_size
        if len(data) < expected_len:
            raise ValueError(f"Incomplete payload. Expected {expected_len} bytes, got {len(data)}")
        readings = []
        offset = 1
        for _ in range(num_readings):
            data_type, value = struct.unpack_from(payload_format, data, offset)
            readings.append((data_type, value))
            offset += payload_size
        return readings
    else:
        if len(data) < payload_size:
            raise ValueError("Incomplete payload")
        data_type, value = struct.unpack(payload_format, data)
        return [(data_type, value)]


def logger_task(log_queue, filename):
    """Worker task to write log entries to a CSV file."""
    file_exists = os.path.isfile(filename)
    with open(filename, mode='a', newline='') as f:
        if not file_exists:
            f.write("device_id,seq,timestamp,arrival_time,duplicate_flag,gap_flag\n")
            f.flush()

        while True:
            log_item = log_queue.get()
            if log_item is None:
                print("Logger received shutdown signal. Draining complete.")
                break

            dev_id, seq, ts, arrival_time, is_duplicate, is_gap = log_item
            f.write(f"{dev_id},{seq},{ts},{arrival_time},{is_duplicate},{is_gap}\n")
            f.flush()
            log_queue.task_done()


# -------------------------------
# ITTP Server Class
# -------------------------------
class ITTPServer:
    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.device_buffers = {}
        self.log_queue = queue.Queue(maxsize=LOG_QUEUE_MAX_SIZE)
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.server_socket.bind((self.host, self.port))
        self.running = True

    def _get_or_create_buffer(self, dev_id):
        if dev_id not in self.device_buffers:
            print(f"New device connected: {dev_id}")
            self.device_buffers[dev_id] = {
                "last_processed_seq": -1,
                "packet_heap": [],
            }
        return self.device_buffers[dev_id]

    def _process_packet(self, data, addr):
        arrival_time = time()
        try:
            dev_id, seq, ts, flags = unpack_ittp_header(data[:header_size])
            msg_type, is_batch = parse_header_flags(flags)

            if msg_type == "HEARTBEAT":
                print(f"Received HEARTBEAT from Device {dev_id}, Seq={seq}, Timestamp={ts}")

            payload = data[header_size:]
            readings = parse_payload(payload, is_batch, msg_type) if msg_type == "DATA" else []
            buffer = self._get_or_create_buffer(dev_id)
            buffer["packet_heap"].append((seq, ts, arrival_time, readings))
            buffer["packet_heap"].sort()
            self._process_buffer(dev_id)

        except ValueError as e:
            print(f"⚠️ Corrupted packet from {addr} — {e}")
        except Exception as e:
            print(f"💥 Critical error: {e}")

    def _process_buffer(self, dev_id):
        buffer = self.device_buffers.get(dev_id)
        if not buffer:
            return

        while buffer["packet_heap"]:
            next_seq, ts, arrival_time, readings = buffer["packet_heap"][0]
            expected_seq = buffer["last_processed_seq"] + 1
            log_data = None

            if next_seq == expected_seq:
                buffer["packet_heap"].pop(0)
                log_data = (dev_id, next_seq, ts, arrival_time, False, False)
                buffer["last_processed_seq"] = next_seq

            elif next_seq < expected_seq:
                buffer["packet_heap"].pop(0)
                log_data = (dev_id, next_seq, ts, arrival_time, True, False)

            elif next_seq > expected_seq:
                time_in_buffer = time() - arrival_time
                if time_in_buffer >= JITTER_TIMEOUT_SECONDS:
                    for missing_seq in range(expected_seq, next_seq):
                        gap_log_data = (dev_id, missing_seq, 0, 0, False, True)
                        self.log_queue.put(gap_log_data)
                    buffer["packet_heap"].pop(0)
                    log_data = (dev_id, next_seq, ts, arrival_time, False, False)
                    buffer["last_processed_seq"] = next_seq
                else:
                    break

            if log_data:
                self.log_queue.put(log_data)

    def start(self):
        threading.Thread(target=logger_task, args=(self.log_queue, LOG_FILENAME), daemon=True).start()
        print(f"Starting UDP server on {self.host}:{self.port}...")

        while self.running:
            try:
                data, addr = self.server_socket.recvfrom(4096)
                threading.Thread(target=self._process_packet, args=(data, addr), daemon=True).start()
            except OSError:
                # Socket closed during shutdown
                break
            except KeyboardInterrupt:
                print("\n[ITTP SERVER] Keyboard interrupt received, shutting down...")
                self.running = False

        self.shutdown()

    def shutdown(self):
        print("Shutting down server...")
        self.server_socket.close()

        # Flush any remaining packets before stopping logger
        for dev_id in list(self.device_buffers.keys()):
            print(f"Flushing remaining packets for device {dev_id}...")
            self._process_buffer(dev_id)

        # Signal the logger to stop
        self.log_queue.put(None)
        print("Server shutdown complete.")


# -------------------------------
# Entry Point
# -------------------------------
if __name__ == "__main__":
    server = ITTPServer("0.0.0.0", 9999)

    def handle_signal(signum, frame):
        print(f"\n[ITTP SERVER] Received signal {signum}, shutting down...")
        server.running = False
        server.shutdown()
        sys.exit(0)

    # Handle Ctrl+C and kill gracefully
    signal.signal(signal.SIGINT, handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)

    server.start()
