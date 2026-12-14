import sys, serial

if len(sys.argv) != 3:
    print("usage: python ota_send.py COM5 Gsm_App.bin")
    sys.exit(1)

port, path = sys.argv[1], sys.argv[2]
data = open(path, "rb").read()
size = len(data)
print(f"File: {path}, {size} bytes")

ACK = bytes([0x06])
ser = serial.Serial(port, 115200, timeout=0.3)

print("Press RESET on the board now...")
while True:                          # keep sending 'U' until the bootloader answers
    ser.write(b"U")
    if ACK in ser.read(64):
        break
print("Bootloader answered")

ser.timeout = 10
ser.write(size.to_bytes(4, "little"))
if ser.read(1) != ACK:
    print("Erase failed or no answer"); sys.exit(1)
print("Erased")

CHUNK = 256
chunks = (size + CHUNK - 1) // CHUNK
for i in range(chunks):
    block = data[i * CHUNK:(i + 1) * CHUNK]
    block += b"\xFF" * (CHUNK - len(block))      # pad the last piece
    ser.write(block)
    if ser.read(1) != ACK:
        print(f"\nNo ACK at chunk {i}"); sys.exit(1)
    print(f"\r{i + 1}/{chunks}", end="")

print("\nDone")
print(ser.read(100).decode(errors="ignore"))