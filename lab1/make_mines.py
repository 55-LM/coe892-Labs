def read_map(path):
    with open(path, "r") as f:
        rows, cols = map(int, f.readline().split())
        grid = []
        for _ in range(rows):
            grid.append([int(x) for x in f.readline().split()])
    return grid, rows, cols

def main():
    grid, rows, cols = read_map("map.txt")
    serial = 1000
    lines = []
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] > 0:
                lines.append(f"{r} {c} {serial}")
                serial += 1
    with open("mines.txt", "w") as f:
        f.write("\n".join(lines) + ("\n" if lines else ""))

if __name__ == "__main__":
    main()
