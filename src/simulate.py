from deck import Deck
from hands import evaluate_hand
from collections import Counter
import itertools
import multiprocessing as mp
from tqdm import tqdm
from collections import defaultdict

rank_order = {
    "Royal Flush": 0,
    "Straight Flush": 1,
    "Four of a Kind": 2,
    "Full House": 3,
    "Flush": 4,
    "Straight": 5,
    "Three of a Kind": 6,
    "Two Pair": 7,
    "One Pair": 8,
    "High Card": 9
}

def run_chunk(trials):
    """Run a chunk of simulations (used by each process)."""
    results = Counter()
    for _ in range(trials):
        deck = Deck()
        deck.shuffle()
        player = deck.deal(3)
        board = deck.deal(5)   

        possible_hands = [list(player) + list(combo) for combo in itertools.combinations(board, 2)]
        hand_ranks = [evaluate_hand(h) for h in possible_hands]
        best_hand = min(hand_ranks, key=lambda h: rank_order[h])
        results[best_hand] += 1
    return results

def simulate(num_trials=1000000, workers=None, chunk_size=100000):
    """Simulate many trials in parallel with progress bar."""
    if workers is None:
        workers = mp.cpu_count()

    # figure out how many chunks are needed
    num_chunks = (num_trials + chunk_size - 1) // chunk_size

    with mp.Pool(processes=workers) as pool:
        results_list = []
        for r in tqdm(pool.imap_unordered(run_chunk, [chunk_size] * (num_chunks - 1) + [num_trials % chunk_size]),
                      total=num_chunks, desc="Simulating"):
            results_list.append(r)

    # combine results
    final_results = Counter()
    for r in results_list:
        final_results.update(r)

    # print results
    for hand, count in final_results.most_common():
        percent = count / num_trials * 100
        print(f"{hand}: {count:,} times ({percent:.4f}%)")

def simulate_starting_hands(num_trials=100000, workers=None):

    if workers is None:
        workers = mp.cpu_count()

    # track outcomes by starting hand
    outcomes = defaultdict(Counter)

    for _ in range(num_trials):
        deck = Deck()
        deck.shuffle()
        player = tuple(sorted(deck.deal(3)))  # tuple of 3 hole cards
        board = deck.deal(5)

        possible_hands = [list(player) + list(combo) for combo in itertools.combinations(board, 2)]
        hand_ranks = [evaluate_hand(h) for h in possible_hands]
        best_hand = min(hand_ranks, key=lambda h: rank_order[h])

        outcomes[player][best_hand] += 1

    # summarize results
    ranked_results = []
    for hand, counts in outcomes.items():
        total = sum(counts.values())
        # compute average "score" based on rank_order
        avg_score = sum((10 - rank_order[r]) * c for r, c in counts.items()) / total
        ranked_results.append((hand, avg_score, counts))

    # sort best to worst
    ranked_results.sort(key=lambda x: x[1], reverse=True)

    # print top 10
    for i, (hand, score, counts) in enumerate(ranked_results[:25], 1):
        print(f"{i}. {hand} → avg score {score:.4f} → distribution: {dict(counts)}")