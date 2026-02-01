import json
import time
from urllib.request import urlopen

API_BASE = "http://127.0.0.1:8000"
COMMAND_LEN = 200
NUM_ROVERS = 10
MAP_FILE = "map.txt"

DIRS = ["N", "E", "S", "W"]
MOVE = {"N": (-1, 0), "E": (0, 1), "S": (1, 0), "W": (0, -1)}

def read_map(path: str):
    with open(path, "r") as f:
        rows, cols = map(int, f.readline().strip().split())
        grid = []
        for _ in range(rows):
            line = f.readline()
            if not line:
                break
            grid.append([int(x) for x in line.strip().split()])
    if len(grid) != rows:
        raise ValueError(f"Expected {rows} rows, got {len(grid)}")
    for r in range(rows):
        if len(grid[r]) != cols:
            raise ValueError(f"Row {r} expected {cols} cols, got {len(grid[r])}")
    return grid, rows, cols

def get_commands(length: int = COMMAND_LEN) -> str:
    url = f"{API_BASE}/lab1/rover/{length}"
    with urlopen(url) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["commands"]

def write_path_file(rover_id: int, visited: set, rows: int, cols: int):
    out = []
    for r in range(rows):
        out.append(" ".join("*" if (r, c) in visited else "0" for c in range(cols)))
    with open(f"path_{rover_id}.txt", "w") as f:
        f.write("\n".join(out) + "\n")

def simulate_rover(grid, rows: int, cols: int, commands: str):
    local = [row[:] for row in grid]
    r, c = 0, 0
    facing_idx = DIRS.index("S")
    visited = {(r, c)}
    for ch in commands:
        if local[r][c] > 0 and ch != "D":
            break
        if ch == "L":
            facing_idx = (facing_idx - 1) % 4
        elif ch == "R":
            facing_idx = (facing_idx + 1) % 4
        elif ch == "D":
            local[r][c] = 0
        elif ch == "M":
            dr, dc = MOVE[DIRS[facing_idx]]
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                r, c = nr, nc
                visited.add((r, c))
    return visited

def main():
    grid, rows, cols = read_map(MAP_FILE)
    start = time.time()
    for rover_id in range(1, NUM_ROVERS + 1):
        cmds = get_commands(COMMAND_LEN)
        visited = simulate_rover(grid, rows, cols, cmds)
        write_path_file(rover_id, visited, rows, cols)
    end = time.time()
    print(f"{end - start:.4f}")

if __name__ == "__main__":
    main()

