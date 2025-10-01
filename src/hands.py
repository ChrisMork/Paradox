from collections import Counter

# rank and suit values (shared globally in hands.py)
rank_values = {
    '2': 2, '3': 3, '4': 4, '5': 5,
    '6': 6, '7': 7, '8': 8, '9': 9,
    'T': 10, 'J': 11, 'Q': 12,
    'K': 13, 'A': 14
}
suit_values = {"♠": 4, "♥": 3, "♦": 2, "♣": 1}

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


def evaluate_hand(cards):
    """Evaluate a 5-card hand. Returns (rank_index, values, suit_value, hand_name)."""
    ranks = [c[:-1] for c in cards]
    suits = [c[-1] for c in cards]
    values = sorted([rank_values[r] for r in ranks], reverse=True)

    counts = Counter(values)
    counts_sorted = sorted(counts.values(), reverse=True)

    is_flush = len(set(suits)) == 1
    is_straight = all(values[i] - 1 == values[i+1] for i in range(4))
    if values == [14, 5, 4, 3, 2]:  # A-2-3-4-5 wheel
        is_straight = True
        values = [5, 4, 3, 2, 1]

    # Default suit tiebreaker = strongest suit in the hand
    suit_tiebreak = max(suits, key=lambda s: suit_values[s])

    if is_straight and is_flush and values[0] == 14:
        return (rank_order["Royal Flush"], values, suit_values[suit_tiebreak], "Royal Flush")
    if is_straight and is_flush:
        return (rank_order["Straight Flush"], values, suit_values[suit_tiebreak], "Straight Flush")
    if counts_sorted == [4, 1]:
        return (rank_order["Four of a Kind"], values, suit_values[suit_tiebreak], "Four of a Kind")
    if counts_sorted == [3, 2]:
        return (rank_order["Full House"], values, suit_values[suit_tiebreak], "Full House")
    if is_flush:
        return (rank_order["Flush"], values, suit_values[suit_tiebreak], "Flush")
    if is_straight:
        return (rank_order["Straight"], values, suit_values[suit_tiebreak], "Straight")
    if counts_sorted == [3, 1, 1]:
        return (rank_order["Three of a Kind"], values, suit_values[suit_tiebreak], "Three of a Kind")
    if counts_sorted == [2, 2, 1]:
        return (rank_order["Two Pair"], values, suit_values[suit_tiebreak], "Two Pair")
    if counts_sorted == [2, 1, 1, 1]:
        return (rank_order["One Pair"], values, suit_values[suit_tiebreak], "One Pair")

    return (rank_order["High Card"], values, suit_values[suit_tiebreak], "High Card")