import itertools
from collections import defaultdict, Counter
from hands import evaluate_hand
from deck import Deck
import multiprocessing as mp
from tqdm import tqdm


def best_hand_from_cards(hand, board):
    """Must use ALL 3 hole cards + EXACTLY 2 board cards"""
    best_eval = None
    for board_combo in itertools.combinations(board, 2):
        combo = list(hand) + list(board_combo)
        ev = evaluate_hand(combo)
        if best_eval is None or ev < best_eval:
            best_eval = ev
    return best_eval


def canonicalize_starting_hand(cards):
    """Normalize 3-card starting hands (Trips, Pairs, Suited, Offsuit)."""
    rank_order_str = "23456789TJQKA"
    rank_values = {r: i for i, r in enumerate(rank_order_str)}

    ranks = [c[:-1] for c in cards]
    suits = [c[-1] for c in cards]

    counts = Counter(ranks)

    # Case 1: trips (AAA, KKK, etc.)
    if len(counts) == 1:
        return f"{ranks[0]}{ranks[0]}{ranks[0]}"

    # Case 2: pairs → always format "pairpair+kicker offsuit"
    if 2 in counts.values():
        pair = [r for r, c in counts.items() if c == 2][0]
        kicker = [r for r, c in counts.items() if c == 1][0]
        return f"{pair}{pair}{kicker} offsuit"

    # Case 3: suited (all different ranks, same suit)
    if len(set(suits)) == 1:
        sorted_ranks = sorted(ranks, key=lambda r: rank_values[r], reverse=True)
        return f"{''.join(sorted_ranks)} suited"

    # Case 4: offsuit (all different ranks, mixed suits)
    sorted_ranks = sorted(ranks, key=lambda r: rank_values[r], reverse=True)
    return f"{''.join(sorted_ranks)} offsuit"


def run_equity_chunk(args):
    """Worker for one chunk of random games."""
    num_players, trials = args
    wins = Counter()
    appearances = Counter()
    outcomes = defaultdict(Counter)

    for _ in range(trials):
        deck = Deck()
        deck.shuffle()

        # deal players + board
        players = [deck.deal(3) for _ in range(num_players)]
        board = deck.deal(5)

        # evaluate players
        evals = [best_hand_from_cards(p, board) for p in players]

        best_eval = min(evals)
        winners = [i for i, ev in enumerate(evals) if ev == best_eval]

        for i, hand in enumerate(players):
            hand_key = canonicalize_starting_hand(hand)
            appearances[hand_key] += 1
            if i in winners:
                wins[hand_key] += 1
                rank_index, values, suit_value, outcome_name = evals[i]
                outcomes[hand_key][outcome_name] += 1

    return wins, appearances, outcomes


def simulate_equity(num_players, trials=1_000_000, chunk_size=100_000, workers=None):
    if workers is None:
        workers = mp.cpu_count()

    num_chunks = (trials + chunk_size - 1) // chunk_size
    tasks = [(num_players, chunk_size) for _ in range(num_chunks)]

    results = defaultdict(lambda: {"wins": 0, "appearances": 0, "outcomes": Counter()})

    # parallel execution with tqdm
    with mp.Pool(processes=workers) as pool:
        for wins, appearances, outcomes in tqdm(pool.imap_unordered(run_equity_chunk, tasks),
                                                total=num_chunks, desc="Simulating equity"):
            for hand, count in appearances.items():
                results[hand]["appearances"] += count
            for hand, count in wins.items():
                results[hand]["wins"] += count
            for hand, oc in outcomes.items():
                results[hand]["outcomes"].update(oc)

    # ---- Print Results ----
    print(f"\nEquity Simulation Results")
    print(f"(Players: {num_players}, Trials: {trials:,})\n")
    print(f"{'Rank':<5} {'Hand':<15} {'Equity %':<10} {'Wins':<10} {'Apps':<10} Outcomes")
    print("-" * 100)

    ranked = sorted(results.items(), key=lambda x: x[1]["wins"] / x[1]["appearances"]
                    if x[1]["appearances"] > 0 else 0,
                    reverse=True)

    for idx, (hand, data) in enumerate(ranked[:50], 1):
        if data["appearances"] == 0:
            equity = 0
        else:
            equity = data["wins"] / data["appearances"]
        outcomes = dict(data["outcomes"])
        print(f"{idx:<5} {hand:<15} {equity:.2%}   {data['wins']:<10} {data['appearances']:<10} {outcomes}")