import sys
from simulate import simulate, simulate_starting_hands
from equity import simulate_equity

def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  py src/main.py simulate             # overall hand distribution")
        print("  py src/main.py starting             # starting hand rankings")
        print("  py src/main.py equity <num_players> # hand equity sim with N players")
        sys.exit(1)

    mode = sys.argv[1].lower()

    if mode == "simulate":
        print("Running overall hand frequency simulation...\n")
        simulate(10_000_000)

    elif mode == "starting":
        print("Evaluating best starting hands...\n")
        simulate_starting_hands(10_000_000)

    elif mode == "equity":
        if len(sys.argv) < 3:
            print("Please specify number of players, e.g.: py src/main.py equity 6")
            sys.exit(1)

        # ✅ safer conversion and clearer errors
        try:
            num_players = int(sys.argv[2])
        except ValueError:
            print("Number of players must be an integer.")
            sys.exit(1)

        if num_players < 2:
            print("Number of players must be at least 2.")
            sys.exit(1)

        print(f"Running equity simulation with {num_players} players...\n")
        simulate_equity(num_players, 100_000_000)

    else:
        print(f"Unknown mode: {mode}")
        print("Valid modes: simulate, starting, equity")
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nSimulation interrupted by user.")