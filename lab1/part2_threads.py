import json
import time
import hashlib
import threading
from urllib.request import urlopen

API_BASE = "http://127.0.0.1:8000"
COMMAND_LEN = 1000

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
        h = hashlib.sha256((pin + serial).encode("utf-8")).hexdigest()
        if h.startswith("000000"):
            return pin
        pin_int += 1

def mines_to_disarm(grid, rows, cols, commands, mines_map):
    local = [row[:] for row in grid]
    r, c = 0, 0
    facing_idx = DIRS.index("S")
    targets = []
    seen = set()

    def add_if_mine(rr, cc):
        if local[rr][cc] > 0 and (rr, cc) in mines_map and (rr, cc) not in seen:
            targets.append(((rr, cc), mines_map[(rr, cc)]))
            seen.add((rr, cc))
            local[rr][cc] = 0

    add_if_mine(r, c)

    for ch in commands:
        if ch == "L":
            facing_idx = (facing_idx - 1) % 4
        elif ch == "R":
            facing_idx = (facing_idx + 1) % 4
        elif ch == "M":
            dr, dc = MOVE[DIRS[facing_idx]]
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                r, c = nr, nc
                add_if_mine(r, c)
        elif ch == "D":
            add_if_mine(r, c)

    return targets

def worker(pos, serial, out_dict, lock):
    t0 = time.time()
    pin = find_pin(serial)
    t1 = time.time()
    with lock:
        out_dict[pos] = (serial, pin, t1 - t0)

def main():
    grid, rows, cols = read_map("map.txt")
    mines_map = read_mines("mines.txt")
    commands = get_commands(COMMAND_LEN)

    targets = mines_to_disarm(grid, rows, cols, commands, mines_map)
    print(f"targets={len(targets)}")

    results = {}
    lock = threading.Lock()
    threads = []

    start = time.time()
    for (pos, serial) in targets:
        t = threading.Thread(target=worker, args=(pos, serial, results, lock))
        t.start()
        threads.append(t)

    for t in threads:
        t.join()
    end = time.time()

    for pos, (serial, pin, dt) in results.items():
        r, c = pos
        print(f"disarmed mine at ({r},{c}) serial={serial} pin={pin} time={dt:.3f}s")

    print(f"mines_disarmed={len(results)}")
    print(f"{end - start:.4f}")

if __name__ == "__main__":
    main()
