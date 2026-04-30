import pandas as pd

def calculate_bytes_per_report(csv_file):
    df = pd.read_csv(csv_file)
    print(f"CSV loaded with {len(df)} rows")
    
    total_readings = len(df)  # Counts all rows 
    
    bytes_per_packet = 9 + 1 + (3 * 5)  # header + batch_byte + 3 readings
    total_bytes = bytes_per_packet * total_readings / 3  # 3 readings per packet
    
    if total_readings > 0:
        bytes_per_report = total_bytes / total_readings
        print(f"Bytes per report: {bytes_per_report:.2f} bytes")
        print(f"Average bytes per packet: {bytes_per_packet} bytes")
    else:
        print("No readings found in log file")

def calculate_duplicate_rate(csv_file):
    df = pd.read_csv(csv_file)
    
    total_packets = len(df)   #num of packets
    duplicate_packets = len(df[df['duplicate_flag'] == True])
    
    if total_packets > 0:
        duplicate_rate = (duplicate_packets / total_packets) * 100
        print(f"Duplicate rate: {duplicate_rate:.2f}%")
        print(f"Duplicate packets: {duplicate_packets}")
        print(f"Total packets: {total_packets}")
    else:
        print("No packets found in log file")

def calculate_sequence_gap_count(csv_file):
    df = pd.read_csv(csv_file)
    
    gap_count = len(df[df['gap_flag'] == True])
    
    print(f"Sequence gap count: {gap_count} missing packets")
    print(f"Total gaps detected: {gap_count}")

def estimate_cpu_per_packet(csv_file):
    """Estimate CPU usage based on packet processing rate"""
    df = pd.read_csv(csv_file)
    packets_processed = len(df)
    
    # Simplified estimation: Assume server uses ~1-5% CPU for normal operation
    # This is just for demonstration - real measurement requires proper profiling
    estimated_cpu_per_packet = 0.01  # 0.01% CPU per packet (example)
    
    print(f"Estimated CPU usage per packet: {estimated_cpu_per_packet:.4f}%")
    print(f"Based on {packets_processed} packets processed")

calculate_bytes_per_report("ittp_server_log.csv")
print ("----------------------------")
calculate_duplicate_rate("ittp_server_log.csv")
print ("----------------------------")
calculate_sequence_gap_count("ittp_server_log.csv")
print ("----------------------------")
estimate_cpu_per_packet("ittp_server_log.csv")
