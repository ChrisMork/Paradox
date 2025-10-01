from deck import Deck
from hands import evaluate_hand, rank_order, suit_values, rank_values
from collections import Counter, defaultdict
import itertools
import multiprocessing as mp
from tqdm import tqdm


def get_outcome_name(rank_index):
    """Convert a rank index back to a hand name string using hands.py rank_order."""
    for name, idx in rank_order.items():
        if idx == rank_index:
            return name
    return "Unknown"


def generate_starting_hands():
    """Generate all canonical 3-card starting hands (deduplicated)."""
    rank_order_str = "23456789TJQKA"
    rank_values = {r: i for i, r in enumerate(rank_order_str, start=2)}

    deck = Deck()
    starting_hands = []

    for combo in itertools.combinations(deck.cards, 3):
        ranks = [c[:-1] for c in combo]
        suits = [c[-1] for c in combo]

        # Normalize representation (trips, suited, offsuit)
        ranks_sorted = sorted(ranks, key=lambda r: rank_values[r], reverse=True)

        if len(set(ranks_sorted)) == 1:
            hand_name = f"{ranks_sorted[0]}{ranks_sorted[0]}{ranks_sorted[0]}"
        elif len(set(suits)) == 1:
            hand_name = f"{''.join(ranks_sorted)} suited"
        else:
            hand_name = f"{''.join(ranks_sorted)} offsuit"

        starting_hands.append((hand_name, combo))

    return starting_hands


def run_parallel(worker_fn, num_trials, chunk_size=10000, workers=None, desc="Simulating"):
    """
    Run any worker function in parallel with progress bar.
    - worker_fn: function that accepts (trials) and returns a result (Counter/dict/etc.)
    - num_trials: total simulations
    - chunk_size: number of trials per chunk
    - workers: number of processes (default: CPU count)
    - desc: label for tqdm progress bar
    """
    if workers is None:
        workers = mp.cpu_count()

    num_chunks = (num_trials + chunk_size - 1) // chunk_size
    tasks = [chunk_size] * (num_chunks - 1) + [num_trials % chunk_size]

    results = []
    with mp.Pool(processes=workers) as pool:
        for result in tqdm(pool.imap_unordered(worker_fn, tasks),
                           total=num_chunks, desc=desc):
            results.append(result)
    return results


def run_chunk(trials):
    """Simulate overall hand frequencies (no starting hand breakdown)."""
    outcomes = Counter()
    for _ in range(trials):
        deck = Deck()
        deck.shuffle()
        player = deck.deal(3)
        board = deck.deal(5)

        possible_hands = [player + list(combo) for combo in itertools.combinations(board, 2)]
        evals = [evaluate_hand(h) for h in possible_hands]

        # Choose the best by tuple ordering: category → values → suit
        best_eval = min(evals)
        hand_name = best_eval[-1]  # last element is the string (e.g. "Flush")

        outcomes[hand_name] += 1
    return outcomes


def simulate(num_trials=10_000_000, workers=None, chunk_size=1_000_000):
    """Simulate many trials in parallel with progress bar (overall hand frequencies)."""
    if workers is None:
        workers = mp.cpu_count()

    num_chunks = (num_trials + chunk_size - 1) // chunk_size
    tasks = [chunk_size] * (num_chunks - 1) + [num_trials % chunk_size]

    with mp.Pool(processes=workers) as pool:
        results_list = []
        for r in tqdm(pool.imap_unordered(run_chunk, tasks),
                      total=num_chunks, desc="Simulating"):
            results_list.append(r)

    # combine results
    final_results = Counter()
    for r in results_list:
        final_results.update(r)

    # print results (aligned and pretty)
    print("\nOverall Hand Frequencies:\n")
    print(f"{'Hand':<15} {'Count':>12} {'Percent':>12}")
    print("-" * 40)
    for hand, count in final_results.most_common():
        percent = count / num_trials * 100
        print(f"{hand:<15} {count:>12,} {percent:>11.4f}%")


def canonicalize_starting_hand(cards):
    """Normalize starting hand representation (remove duplicate suits, order ranks descending)."""
    rank_order_str = "23456789TJQKA"
    ranks = [c[:-1] for c in cards]
    suits = [c[-1] for c in cards]

    # Sort ranks in descending order (A > K > Q > ...)
    ranks_sorted = sorted(ranks, key=lambda r: rank_order_str.index(r), reverse=True)

    # Case 1: trips (all ranks same)
    if len(set(ranks_sorted)) == 1:
        return f"{ranks_sorted[0]}{ranks_sorted[0]}{ranks_sorted[0]}"

    # Case 2: all same suit (suited hand)
    if len(set(suits)) == 1:
        return f"{''.join(ranks_sorted)} suited"

    # Case 3: mixed suits
    return f"{''.join(ranks_sorted)} offsuit"


def run_starting_hands_chunk(trials):
    outcomes = defaultdict(Counter)
    for _ in range(trials):
        deck = Deck()
        deck.shuffle()
        raw_hand = deck.deal(3)
        hand = canonicalize_starting_hand(raw_hand)  # normalize immediately
        board = deck.deal(5)

        possible_hands = [list(raw_hand) + list(combo) for combo in itertools.combinations(board, 2)]
        evals = [evaluate_hand(h) for h in possible_hands]

        best_eval = min(evals)
        hand_name = best_eval[-1]  # extract the string name

        outcomes[hand][hand_name] += 1

    return outcomes


def simulate_starting_hands(num_trials=10_000_000, workers=None, chunk_size=100_000):
    """
    Simulate starting hands over many trials, in parallel with progress bar.
    Groups equivalent hands (e.g., AKQ suited, TTT, etc.).
    Scores them based on both hand category strength and card rank bonus.
    """
    all_outcomes = defaultdict(Counter)

    # run chunks in parallel
    chunks = run_parallel(
        run_starting_hands_chunk,
        num_trials,
        chunk_size=chunk_size,
        workers=workers,
        desc="Simulating starting hands"
    )

    # combine all results
    for c in chunks:
        for hand, counts in c.items():
            all_outcomes[hand].update(counts)

    # setup for rank bonus
    rank_order_str = "23456789TJQKA"
    rank_values = {r: i for i, r in enumerate(rank_order_str, start=2)}

    ranked_results = []
    for hand, counts in all_outcomes.items():
        total = sum(counts.values())
        if total == 0:
            continue

        # Compute weighted score
        score_sum = 0
        for hand_name, count in counts.items():
            rank_idx = rank_order[hand_name]
            base_score = (10 - rank_idx) * 1000  # category weight

            # small bonus for card ranks (e.g. AAA > KKK)
            card_bonus = sum(rank_values.get(card[0], 0) for card in hand)

            # suit bonus (max suit in starting hand)
            suit_bonus = max(suit_values.get(c[-1], 0) for c in hand)

            total_score = base_score + card_bonus * 10 + suit_bonus
            score_sum += total_score * count

        avg_score = score_sum / total
        ranked_results.append((hand, avg_score, counts))

    # Sort highest to lowest by avg_score
    ranked_results.sort(key=lambda x: x[1], reverse=True)

      # show top 25
    print("\nTop Starting Hands:\n")

    # Flip the order so weaker → stronger left to right
    display_order = [
        "High Card", "One Pair", "Two Pair", "Three of a Kind",
        "Straight", "Flush", "Full House", "Four of a Kind",
        "Straight Flush", "Royal Flush"
    ]

    headers = ["Rank", "Hand", "Avg Score"] + display_order
    print(f"{headers[0]:<5} {headers[1]:<12} {headers[2]:<10}", end=" ")
    for h in headers[3:]:
        print(f"{h:<18}", end="")  # widen spacing for clarity
    print()
    print("-" * (5 + 12 + 10 + 18 * len(display_order)))

    for i, (hand, score, counts) in enumerate(ranked_results[:25], 1):
        print(f"{i:<5} {hand:<12} {score:<10.4f}", end=" ")
        for h in display_order:
            print(f"{counts.get(h, 0):<18}", end="")
        print()

    return ranked_results