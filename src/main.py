from simulate import simulate, simulate_starting_hands

def main():
    print("Running Paradox overall frequency simulation...\n")
    simulate(100_000_000)   # overall hand frequencies

    print("\nEvaluating best starting hands...\n")
    simulate_starting_hands(100_000_000)   # starting hand rankings

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nSimulation interrupted by user.")