# I am doing a monte carlo simulation instead of brute forcing the math since that would literally be 10 of billions of calculations.
import random

# I am establishing the suits and ranks, it's the same as normal Texas Hold'em
suits = ["♠", "♥", "♦", "♣"]
ranks = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']

class Deck:
    def __init__(self):
        self.cards = [f"{rank}{suit}" for suit in suits for rank in ranks] # This is creating a list of all the possible cards in a deck. where the f string is just formatting them together.

    def shuffle(self):
        random.shuffle(self.cards)

    def deal(self, num=1):
        dealt_cards = self.cards[:num] # list splicing.. Taking and [number] of cards from the front of the deck
        self.cards = self.cards[num:] # More list splicing.. but this is to remove cards from the total deck. for example if I use num=3 it would update the remainder of the deck after those first 3 indexed cards that I was dealt.
        return dealt_cards