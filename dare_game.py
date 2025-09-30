#!/usr/bin/env python3
"""
Truth or Dare: Challenge Arena
Interactive CLI plus a --simulate mode for quick smoke tests.
"""
import random
import argparse
import json
import os
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any

POINTS = {"Mild": 10, "Medium": 25, "Spicy": 50}
CATEGORIES = ["Personal", "Creative", "Physical", "Social"]

# Challenge decks from the user's spec
CHALLENGES = {
    "Personal": {
        "Truth": {
            "Mild": ["What’s a food you secretly hate but pretend to like?"],
            "Medium": ["Share a time you lied to get out of trouble."],
            "Spicy": ["Reveal a crush you’ve never told anyone about."]
        },
        "Dare": {
            "Mild": ["Share your lock screen wallpaper with the group."],
            "Medium": ["Hand over your phone and let someone pick a random photo to show."],
            "Spicy": ["Let another player read the last 3 texts you sent out loud."]
        }
    },
    "Creative": {
        "Truth": {
            "Mild": ["If your life were a cartoon, which character archetype would you be?"],
            "Medium": ["Pitch a 1-sentence movie about your group of friends."],
            "Spicy": ["If you had to design a tattoo for yourself right now, what would it be and where?"]
        },
        "Dare": {
            "Mild": ["Draw a quick doodle with your eyes closed and show it."],
            "Medium": ["Make up a short rap or poem about someone in the group."],
            "Spicy": ["Recreate a dramatic movie scene using objects in the room."]
        }
    },
    "Physical": {
        "Truth": {
            "Mild": ["What’s the laziest thing you’ve done this week?"],
            "Medium": ["When was the last time you skipped exercise or physical activity on purpose?"],
            "Spicy": ["Have you ever faked being sick to avoid something?"]
        },
        "Dare": {
            "Mild": ["Do 5 jumping jacks while making sound effects."],
            "Medium": ["Balance a random object on your head for 30 seconds."],
            "Spicy": ["Pretend you’re an animal chosen by the group for 1 full minute."]
        }
    },
    "Social": {
        "Truth": {
            "Mild": ["Who in the group do you think would survive a zombie apocalypse the longest?"],
            "Medium": ["If you had to trade lives with someone here for a day, who would it be?"],
            "Spicy": ["What do you think is the most annoying habit of someone in this room?"]
        },
        "Dare": {
            "Mild": ["Give a compliment to the person on your left."],
            "Medium": ["Record a funny 10-second video and send it to your story (or pretend)."],
            "Spicy": ["Call or DM someone outside the group and say, ‘Guess what? I just thought of you.’"]
        }
    }
}

BONUS_ROUNDS = [
    "Double Trouble",
    "Speed Round",
    "Wildcard Swap"
]

TEAM_CHALLENGES = {
    "Mild": ("Create a 10-second group dance.", 10),
    "Medium": ("Build a human tower/pyramid with at least 3 people.", 25),
    "Spicy": ("As a team, prank-call someone chosen by the other team.", 50),
}

POWER_UPS = ["Skip Shield", "Point Steal", "Truth Amplifier", "Team Boost"]

@dataclass
class Player:
    name: str
    score: int = 0
    powerups: Dict[str, int] = field(default_factory=lambda: {p: 1 for p in POWER_UPS})

    def has_powerup(self, name: str) -> bool:
        return self.powerups.get(name, 0) > 0

    def use_powerup(self, name: str) -> bool:
        if self.has_powerup(name):
            self.powerups[name] -= 1
            return True
        return False

    def to_dict(self) -> Dict[str, Any]:
        return {"name": self.name, "score": self.score, "powerups": self.powerups}

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> 'Player':
        p = Player(d.get("name", "Player"))
        p.score = int(d.get("score", 0))
        p.powerups = {k: int(v) for k, v in d.get("powerups", {}).items()}
        return p

class Game:
    def __init__(self, players: List[Player], simulate: bool = False, autosave_path: Optional[str] = None):
        self.players = players
        self.simulate = simulate
        self.round = 0
        self.category_index = 0
        self.autosave_path = autosave_path

    def next_category(self) -> str:
        cat = CATEGORIES[self.category_index % len(CATEGORIES)]
        self.category_index += 1
        return cat

    def spin_wheel(self):
        challenge_type = random.choice(["Truth", "Dare"]) 
        difficulty = random.choices(["Mild", "Medium", "Spicy"], weights=[0.5, 0.35, 0.15])[0]
        category = self.next_category()
        return challenge_type, difficulty, category

    def draw_challenge(self, category: str, challenge_type: str, difficulty: str) -> str:
        pool = CHALLENGES.get(category, {}).get(challenge_type, {}).get(difficulty, [])
        return random.choice(pool) if pool else "(No challenge found.)"

    def bonus_round_event(self, current_player_index: int):
        # every 4th round introduce bonus or team challenge
        event_choice = random.choice(["Bonus", "Team", "Both"])
        return event_choice

    def apply_points(self, player: Player, difficulty: str, bonus: int = 0):
        pts = POINTS.get(difficulty, 0) + bonus
        player.score += pts
        return pts

    def run_turn(self, player: Player, player_index: int):
        self.round += 1
        print(f"\n--- Round {self.round} | Player: {player.name} ---")

        # check for 4th round events
        if self.round % 4 == 0:
            event = self.bonus_round_event(player_index)
            if event in ("Team", "Both"):
                # run a team challenge
                severity = random.choices(["Mild", "Medium", "Spicy"], weights=[0.5,0.35,0.15])[0]
                prompt, pts = TEAM_CHALLENGES[severity]
                print(f"Team Challenge ({severity}): {prompt} — {pts} pts to each completing team member")
                # split into two teams for demo
                team = self.build_team_for_player(player_index)
                success = True if self.simulate else (input(f"Did team complete it successfully? (y/n): ") == 'y')
                if success:
                    for p in team:
                            p.score += pts
                            # team win bonus
                            p.score += 30
                    print(f"Each member of the team earned {pts} pts")
                if event == "Team":
                    return
            if event in ("Bonus", "Both"):
                bonus = random.choice(BONUS_ROUNDS)
                print(f"Bonus Round: {bonus}")
                if bonus == "Double Trouble":
                    # player must do both a truth and dare
                    t1 = self.spin_wheel()
                    # ensure category rotation consumed appropriately
                    # run truth
                    # For simplicity, pick current category again and run both
                    ctype1, diff1, cat1 = "Truth", random.choices(["Mild","Medium","Spicy"],[0.5,0.35,0.15])[0], self.next_category()
                    ctype2, diff2, cat2 = "Dare", random.choices(["Mild","Medium","Spicy"],[0.5,0.35,0.15])[0], self.next_category()
                    q1 = self.draw_challenge(cat1, ctype1, diff1)
                    q2 = self.draw_challenge(cat2, ctype2, diff2)
                    print(f"Double Trouble - 1) {ctype1} ({diff1}) in {cat1}: {q1}")
                    print(f"Double Trouble - 2) {ctype2} ({diff2}) in {cat2}: {q2}")
                    completed = True if self.simulate else (input("Completed both? (y/n): ") == 'y')
                    if completed:
                        pts = POINTS[diff1] + POINTS[diff2] + 30
                        player.score += pts
                        print(f"{player.name} earned {pts} pts (double + bonus)")
                    return
                elif bonus == "Speed Round":
                    # single challenge, sped up -> simulate acceptance reduced by time constraint
                    ctype, diff, cat = self.spin_wheel()
                    q = self.draw_challenge(cat, ctype, diff)
                    print(f"Speed Round - {ctype} ({diff}) in {cat}: {q} — 15 seconds")
                    completed = True if self.simulate else (input("Completed in time? (y/n): ") == 'y')
                    if completed:
                        pts = POINTS[diff] + 30
                        player.score += pts
                        print(f"{player.name} earned {pts} pts (bonus +30)")
                    return
                elif bonus == "Wildcard Swap":
                    # swap with another player
                    other = random.choice([p for p in self.players if p is not player])
                    print(f"Wildcard Swap: swap challenge with {other.name}")
                    # simple swap: let other take a normal turn now
                    self.run_turn(other, self.players.index(other))
                    return

        # normal spin
        ctype, diff, cat = self.spin_wheel()
        q = self.draw_challenge(cat, ctype, diff)
        print(f"Spun: {ctype} ({diff}) in {cat}")
        print(q)

        # allow power-up usage
        if not self.simulate:
            use = input(f"{player.name}, do you want to use a power-up? (list: {player.powerups}) (enter name or blank): ")
        else:
            use = None

        if use:
            use = use.strip()
            if use in POWER_UPS and player.has_powerup(use):
                player.use_powerup(use)
                print(f"Used {use}")
                if use == "Skip Shield" and ctype == "Dare":
                    print("Dare skipped without penalty.")
                    return
                if use == "Point Steal":
                    victim = random.choice([p for p in self.players if p is not player])
                    stolen = min(10, victim.score)
                    victim.score -= stolen
                    player.score += stolen
                    print(f"Stole {stolen} pts from {victim.name}")
                if use == "Truth Amplifier" and ctype == "Truth" and diff == "Medium":
                    diff = "Spicy"
                    print("Truth upgraded to Spicy!")
                if use == "Team Boost":
                    team = self.build_team_for_player(player_index)
                    # for simplicity, treat as everyone participates and shares points
                    completed = True if self.simulate else (input("Did the team complete together? (y/n): ") == 'y')
                    if completed:
                        pts_each = POINTS[diff]
                        for p in team:
                            p.score += pts_each
                        print(f"Each team member got {pts_each} pts")
                        return

        # ask if they completed
        if self.simulate:
            # simulate probability based on difficulty
            probs = {"Mild": 0.9, "Medium": 0.7, "Spicy": 0.4}
            success = random.random() < probs[diff]
        else:
            ans = input("Did you complete the challenge? (y/n): ")
            success = ans.strip().lower().startswith('y')

        if success:
            pts = self.apply_points(player, diff)
            print(f"{player.name} succeeded and earned {pts} pts")
        else:
            print(f"{player.name} did not complete it. No points.")

    def build_team_for_player(self, index: int) -> List[Player]:
        # simple two-team split by alternating players, return player's team
        team1 = [p for i,p in enumerate(self.players) if i % 2 == 0]
        team2 = [p for i,p in enumerate(self.players) if i % 2 == 1]
        return team1 if index % 2 == 0 else team2

    def leaderboard(self):
        print("\n--- Leaderboard ---")
        for p in sorted(self.players, key=lambda x: -x.score):
            print(f"{p.name}: {p.score} pts")

    def play(self, max_rounds: Optional[int] = None):
        current = 0
        while True:
            if max_rounds and self.round >= max_rounds:
                break
            player = self.players[current]
            self.run_turn(player, current)
            # autosave after each turn if path provided
            if getattr(self, 'autosave_path', None):
                try:
                    self.save(self.autosave_path)
                except Exception as e:
                    print(f"Warning: failed to autosave: {e}")
            current = (current + 1) % len(self.players)
            if not self.simulate:
                cont = input("Continue? (y/n): ")
                if not cont.strip().lower().startswith('y'):
                    break
        self.leaderboard()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "players": [p.to_dict() for p in self.players],
            "round": self.round,
            "category_index": self.category_index
        }

    def save(self, path: str) -> None:
        data = self.to_dict()
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)

    @staticmethod
    def load(path: str, simulate: bool = False, autosave_path: Optional[str] = None) -> 'Game':
        if not os.path.exists(path):
            raise FileNotFoundError(path)
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        players = [Player.from_dict(d) for d in data.get('players', [])]
        g = Game(players, simulate=simulate, autosave_path=autosave_path)
        g.round = int(data.get('round', 0))
        g.category_index = int(data.get('category_index', 0))
        return g


def main():
    parser = argparse.ArgumentParser(description="Truth or Dare: Challenge Arena CLI")
    parser.add_argument("--simulate", action="store_true", help="Run a quick simulated game (no prompts)")
    parser.add_argument("--players", type=int, default=4, help="Number of players for simulate mode")
    parser.add_argument("--rounds", type=int, default=8, help="Max rounds to run in simulate mode")
    parser.add_argument("--save", type=str, default=None, help="Path to save game state (autosave after each turn)")
    parser.add_argument("--load", type=str, default=None, help="Path to load saved game state")
    args = parser.parse_args()

    if args.simulate:
        players = [Player(f"P{idx+1}") for idx in range(args.players)]
        game = Game(players, simulate=True, autosave_path=args.save)
        game.play(max_rounds=args.rounds)
        return

    # interactive setup
    if args.load:
        try:
            game = Game.load(args.load, simulate=args.simulate, autosave_path=args.save)
            print(f"Loaded game from {args.load}. Resuming...")
            if args.simulate:
                game.play(max_rounds=args.rounds)
            else:
                game.play()
            return
        except Exception as e:
            print(f"Failed to load game: {e}")

    n = int(input("Number of players: "))
    players = []
    for i in range(n):
        name = input(f"Player {i+1} name: ")
        players.append(Player(name.strip() or f"Player{i+1}"))
    game = Game(players, simulate=False, autosave_path=args.save)
    game.play()

if __name__ == '__main__':
    main()
