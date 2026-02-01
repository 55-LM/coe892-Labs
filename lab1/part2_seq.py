import json
import time
import hashlib
from urllib.request import urlopen

API_BASE = "http://127.0.0.1:8000"
COMMAND_LEN = 50000

DIRS = ["N", "E", "S", "W"]
MOVE = {"N": (-1, 0), "E": (0, 1), "S": (1, 0), "W": (0, -1)}

def read_map(path):
    with open(path, "r") as f:
        rows, cols = map(int, f.readline().split())
        grid = []
        for _ in range(rows):
            grid.append([int(x) for x in f.readline().split()])
    return grid, rows, cols

def read_mines(path):
    mines = {}
    with open(path, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r, c, serial = line.split()
            mines[(int(r), int(c))] = serial
    return mines

def get_commands(length=COMMAND_LEN):
    url = f"{API_BASE}/lab1/rover/{length}"
    with urlopen(url) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["commands"]

def find_pin(serial):
    pin_int = 0
    while True:
        pin = str(pin_int)
        h = hashlib.sha256((serial + pin).encode("utf-8")).hexdigest()
        if h.startswith("000000"):
            return pin
        pin_int += 1

def main():
    grid, rows, cols = read_map("map.txt")
    mines_map = read_mines("mines.txt")
    commands = get_commands(COMMAND_LEN)

    local = [row[:] for row in grid]
    r, c = 0, 0
    facing_idx = DIRS.index("S")
    disarmed = set()

    start_total = time.time()
    disarm_count = 0

    for ch in commands:
        if local[r][c] > 0 and ch != "D":
            break

        if ch == "L":
            facing_idx = (facing_idx - 1) % 4
        elif ch == "R":
            facing_idx = (facing_idx + 1) % 4
        elif ch == "M":
            dr, dc = MOVE[DIRS[facing_idx]]
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                r, c = nr, nc
        elif ch == "D":
            if local[r][c] > 0 and (r, c) in mines_map and (r, c) not in disarmed:
                serial = mines_map[(r, c)]
                t0 = time.time()
                pin = find_pin(serial)
                t1 = time.time()
                print(f"disarmed mine at ({r},{c}) serial={serial} pin={pin} time={t1-t0:.3f}s")
                disarmed.add((r, c))
                local[r][c] = 0
                disarm_count += 1

    end_total = time.time()
    print(f"mines_disarmed={disarm_count}")
    print(f"{end_total - start_total:.4f}")

if __name__ == "__main__":
    main()


