
import random

class GuessingGame:
    def __init__(self):
        self.new_game()

    def new_game(self):
        self.secret = random.randint(1, 5)
        self.attempts = 0
        self.finished = False

    def guess(self, value):
        if self.finished:
            return "Game finished. Choose New Game."
        try:
            number = int(str(value).strip())
        except (TypeError, ValueError):
            return "Enter a whole number from 1 to 5. This does not use an attempt."
        if str(number) != str(value).strip() or not 1 <= number <= 5:
            return "Enter a whole number from 1 to 5. This does not use an attempt."
        self.attempts += 1
        if number == self.secret:
            self.finished = True
            return f"Correct! You won in {self.attempts} guess(es)."
        if self.attempts >= 3:
            self.finished = True
            return f"You are out of guesses. The number was {self.secret}. You lost."
        return "Too low!" if number < self.secret else "Too high!"