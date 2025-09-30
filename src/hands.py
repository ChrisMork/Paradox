from collections import Counter # This is easier than just importing collections because then I would need to do yada yada = collections.Counter(ranks) instead of just Counter(ranks)

def evaluate_hand(cards):
    """This is just taking a list of 5 whole cards and returning the rank of the hand as a string"""

    # I am seperating the tanks and suits into their own individual lists
    ranks = [card[:-1] for card in cards]
    suits = [c[-1:] for c in cards]

    # Numbering the ranks for each card incluiding facecards so it is easier to compare for Mr. computer.
    rank_values = {
            '2': 2, '3': 3, '4': 4, '5': 5,
            '6': 6, '7': 7, '8': 8, '9': 9,
            '10': 10, 'J': 11, 'Q': 12,
            'K': 13, 'A': 14
    }

    values = sorted([rank_values[r] for r in ranks])

    # overall counter 
    rank_counts = Counter(ranks)
    counts = sorted(rank_counts.values(), reverse=True)

    # The rest of these are checks for the different possible hands combinations such as flushes straits full houses etc.

    # Check flush
    is_flush = len(set(suits)) == 1

    # Check straight (consecutive values)
    is_straight = all(values[i] + 1 == values[i+1] for i in range(4))
    if values == [2, 3, 4, 5, 14]:  # special case A-2-3-4-5 straight
        is_straight = True

    
    # Determine hand rank
    if is_straight and is_flush:
        if values == [10, 11, 12, 13, 14]:
            return "Royal Flush"
        else:
            return "Straight Flush"
    elif counts == [4, 1]:
        return "Four of a Kind"
    elif counts == [3, 2]:
        return "Full House"
    elif is_flush:
        return "Flush"
    elif is_straight:
        return "Straight"
    elif counts == [3, 1, 1]:
        return "Three of a Kind"
    elif counts == [2, 2, 1]:
        return "Two Pair"
    elif counts == [2, 1, 1, 1]:
        return "One Pair"
    else:
        return "High Card"