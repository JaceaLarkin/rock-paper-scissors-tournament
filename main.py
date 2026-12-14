"""Run a round-robin rock-paper-scissors tournament."""
import csv
import time


class InvalidResultError(Exception):
    """Raised for results other than win, loss, or tie."""


class Player:
    """Player, predetermined plays, and cumulative tournament stats."""
    stats = ("series_wins", "series_losses", "series_ties",
             "round_wins", "round_losses", "round_ties")

    def __init__(self, name, plays):
        """Store the player's name and plays; initialize all stats to zero."""
        self.name, self.plays = name, plays
        for stat in self.stats:
            setattr(self, stat, 0)

    def get_play(self, round_number):
        """Return the predetermined play for match 1 through 5."""
        if not isinstance(round_number, int) or not 1 <= round_number <= 5:
            raise ValueError("Round must be an integer from 1 to 5.")
        return self.plays[round_number - 1]

    @staticmethod
    def validate(result):
        """Normalize win, loss, or tie; reject other values."""
        if not isinstance(result, str) or result.lower() not in ("win", "loss", "tie"):
            raise InvalidResultError("Must pass in 'win', 'loss', or 'tie'.")
        return result.lower()

    def record_round(self, result):
        """Add one round result from this player's perspective."""
        result = self.validate(result)
        key = {"win": "wins", "loss": "losses", "tie": "ties"}[result]
        self.round_wins += (key == "wins")
        self.round_losses += (key == "losses")
        self.round_ties += (key == "ties")

    def record_series(self, result):
        """Add one series result from this player's perspective."""
        result = self.validate(result)
        key = {"win": "wins", "loss": "losses", "tie": "ties"}[result]
        self.series_wins += (key == "wins")
        self.series_losses += (key == "losses")
        self.series_ties += (key == "ties")

    def __str__(self):
        """Format the player name and all six cumulative statistics."""
        return f"{self.name}: " + ", ".join(f"{s}={getattr(self, s)}" for s in self.stats)


def load_players(filename):
    """Load valid CSV rows; report and skip bad rows."""
    players = []
    try:
        with open(filename, newline="", encoding="utf-8-sig") as file:
            for number, row in enumerate(csv.reader(file), 1):
                if number == 1 and row and row[0].strip().lower() == "name":
                    continue
                if len(row) != 6 or not row[0].strip() or any(
                    play.strip().lower() not in ("r", "p", "s") for play in row[1:]
                ):
                    print(f"Skipping malformed row {number}.")
                    continue
                players.append(Player(row[0].strip(), [p.strip().lower() for p in row[1:]]))
    except OSError as error:
        print(f"Could not read {filename}: {error}")
    return players


def round_result(a, b):
    """Return the first player's result for two rock-paper-scissors plays."""
    if a == b:
        return "tie"
    return "win" if (a, b) in (("r", "s"), ("s", "p"), ("p", "r")) else "loss"


def play_series(a, b, number, speed):
    """Play five matches, update both players, and display the series result."""
    score = {"win": 0, "loss": 0, "tie": 0}
    names = {"r": "Rock", "p": "Paper", "s": "Scissors"}
    print(f"\nSERIES {number}: {a.name} vs. {b.name}")
    for match in range(1, 6):
        ap, bp = a.get_play(match), b.get_play(match)
        result = round_result(ap, bp)
        other = {"win": "loss", "loss": "win", "tie": "tie"}[result]
        a.record_round(result)
        b.record_round(other)
        score[result] += 1
        outcome = "It's a tie!" if result == "tie" else f"{(a if result == 'win' else b).name} wins!"
        print(f"Match {match}: {a.name} ({names[ap]}) vs. {b.name} ({names[bp]}) - {outcome}")
        time.sleep(speed)

    result = "win" if score["win"] > score["loss"] else "loss" if score["win"] < score["loss"] else "tie"
    other = {"win": "loss", "loss": "win", "tie": "tie"}[result]
    a.record_series(result)
    b.record_series(other)
    verb = {"win": "beats", "loss": "loses to", "tie": "ties"}[result]
    print(f"SERIES RESULT: {a.name} {verb} {b.name} ({score['win']}-{score['loss']}-{score['tie']})")
    time.sleep(speed)


def run(filename="players.csv", speed=0.25):
    """Load players, play every unique pairing, and print standings."""
    players = load_players(filename)
    if len(players) < 2:
        print("At least two valid players are required.")
        return
    number = 0
    for i in range(len(players)):
        for j in range(i + 1, len(players)):
            number += 1
            play_series(players[i], players[j], number, speed)

    order = lambda p: (-p.series_wins, -p.round_wins, p.round_losses, p.name.casefold())
    print("\nPlayer           SW  SL  ST  RW  RL  RT")
    for p in sorted(players, key=order):
        print(f"{p.name:<16}{p.series_wins:>3}{p.series_losses:>4}{p.series_ties:>4}"
              f"{p.round_wins:>4}{p.round_losses:>4}{p.round_ties:>4}")
    best = max((p.series_wins, p.round_wins, -p.round_losses) for p in players)
    champs = sorted((p.name for p in players
                     if (p.series_wins, p.round_wins, -p.round_losses) == best), key=str.casefold)
    print(f"\n{'Co-champions' if len(champs) > 1 else 'Champion'}: {', '.join(champs)}")
    series = len(players) * (len(players) - 1) // 2
    print(f"Total Series Played: {series}\nTotal Matches Played: {series * 5}")


if __name__ == "__main__":
    """Start the tournament with the supplied player file and pacing."""
    speed = 0.25
    run("players.csv", speed)



