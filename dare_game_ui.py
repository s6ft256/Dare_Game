import streamlit as st
import random
import json
from dare_game import POINTS, CATEGORIES, CHALLENGES, BONUS_ROUNDS, TEAM_CHALLENGES, POWER_UPS, Player, Game

st.set_page_config(page_title="Truth or Dare: Challenge Arena", page_icon="🎲", layout="centered")
st.title("Truth or Dare: Challenge Arena 🎲")

# Session state helpers
def get_game():
    if "game" not in st.session_state:
        st.session_state.game = None
    return st.session_state.game

def save_game(path):
    game = get_game()
    if game:
        game.save(path)
        st.success(f"Game saved to {path}")

def load_game(path):
    try:
        game = Game.load(path)
        st.session_state.game = game
        st.success(f"Game loaded from {path}")
    except Exception as e:
        st.error(f"Failed to load: {e}")

# Setup
if get_game() is None:
    st.header("Setup Players")
    num_players = st.number_input("Number of players", min_value=2, max_value=10, value=4)
    names = []
    for i in range(num_players):
        names.append(st.text_input(f"Player {i+1} name", value=f"Player{i+1}"))
    if st.button("Start Game"):
        players = [Player(name) for name in names]
        st.session_state.game = Game(players)
        st.session_state.turn = 0
        st.experimental_rerun()
    st.markdown("---")
    st.file_uploader("Load saved game", type=["json"], on_change=lambda: load_game(st.session_state.uploaded_file.name))
else:
    game = get_game()
    st.header(f"Round {game.round+1}")
    current = game.round % len(game.players)
    player = game.players[current]
    st.subheader(f"Current Player: {player.name}")
    # Spin wheel
    if "spun" not in st.session_state or not st.session_state.spun:
        if st.button("Spin Challenge Wheel 🎡"):
            ctype = random.choice(["Truth", "Dare"])
            diff = random.choices(["Mild", "Medium", "Spicy"], weights=[0.5,0.35,0.15])[0]
            cat = CATEGORIES[game.category_index % len(CATEGORIES)]
            game.category_index += 1
            st.session_state.spun = True
            st.session_state.ctype = ctype
            st.session_state.diff = diff
            st.session_state.cat = cat
            st.session_state.challenge = random.choice(CHALLENGES[cat][ctype][diff])
    if st.session_state.get("spun", False):
        st.info(f"Challenge: {st.session_state.ctype} ({st.session_state.diff}) in {st.session_state.cat}")
        st.write(st.session_state.challenge)
        # Power-ups
        st.write(f"Power-ups: {player.powerups}")
        powerup = st.selectbox("Use a power-up?", ["None"] + POWER_UPS)
        if st.button("Apply Power-up") and powerup != "None" and player.has_powerup(powerup):
            player.use_powerup(powerup)
            st.success(f"{player.name} used {powerup}")
            if powerup == "Skip Shield" and st.session_state.ctype == "Dare":
                st.success("Dare skipped without penalty.")
                st.session_state.spun = False
            if powerup == "Point Steal":
                victim = random.choice([p for p in game.players if p is not player])
                stolen = min(10, victim.score)
                victim.score -= stolen
                player.score += stolen
                st.success(f"Stole {stolen} pts from {victim.name}")
            if powerup == "Truth Amplifier" and st.session_state.ctype == "Truth" and st.session_state.diff == "Medium":
                st.session_state.diff = "Spicy"
                st.success("Truth upgraded to Spicy!")
            if powerup == "Team Boost":
                team = game.build_team_for_player(current)
                st.write(f"Team: {[p.name for p in team]}")
                if st.button("Team completed together?"):
                    pts_each = POINTS[st.session_state.diff]
                    for p in team:
                        p.score += pts_each
                    st.success(f"Each team member got {pts_each} pts")
                    st.session_state.spun = False
        # Complete challenge
        if st.button("Completed challenge?"):
            pts = POINTS[st.session_state.diff]
            player.score += pts
            st.success(f"{player.name} succeeded and earned {pts} pts")
            st.session_state.spun = False
        if st.button("Did not complete challenge"):
            st.warning(f"{player.name} did not complete it. No points.")
            st.session_state.spun = False
    # Bonus rounds and team challenges every 4th round
    if (game.round+1) % 4 == 0:
        st.subheader("Bonus Round or Team Challenge!")
        event = random.choice(["Bonus", "Team", "Both"])
        st.write(f"Event: {event}")
        if event in ("Team", "Both"):
            severity = random.choices(["Mild", "Medium", "Spicy"], weights=[0.5,0.35,0.15])[0]
            prompt, pts = TEAM_CHALLENGES[severity]
            st.write(f"Team Challenge ({severity}): {prompt} — {pts} pts to each completing team member (+30 bonus)")
            if st.button("Team completed?"):
                team = game.build_team_for_player(current)
                for p in team:
                    p.score += pts + 30
                st.success(f"Each member of the team earned {pts+30} pts")
        if event in ("Bonus", "Both"):
            bonus = random.choice(BONUS_ROUNDS)
            st.write(f"Bonus Round: {bonus}")
            if bonus == "Double Trouble":
                ctype1, diff1, cat1 = "Truth", random.choices(["Mild","Medium","Spicy"],[0.5,0.35,0.15])[0], CATEGORIES[game.category_index % len(CATEGORIES)]
                game.category_index += 1
                ctype2, diff2, cat2 = "Dare", random.choices(["Mild","Medium","Spicy"],[0.5,0.35,0.15])[0], CATEGORIES[game.category_index % len(CATEGORIES)]
                game.category_index += 1
                q1 = random.choice(CHALLENGES[cat1][ctype1][diff1])
                q2 = random.choice(CHALLENGES[cat2][ctype2][diff2])
                st.write(f"Double Trouble - 1) {ctype1} ({diff1}) in {cat1}: {q1}")
                st.write(f"Double Trouble - 2) {ctype2} ({diff2}) in {cat2}: {q2}")
                if st.button("Completed both?"):
                    pts = POINTS[diff1] + POINTS[diff2] + 30
                    player.score += pts
                    st.success(f"{player.name} earned {pts} pts (double + bonus)")
            elif bonus == "Speed Round":
                ctype, diff, cat = random.choice(["Truth", "Dare"]), random.choices(["Mild","Medium","Spicy"],[0.5,0.35,0.15])[0], CATEGORIES[game.category_index % len(CATEGORIES)]
                game.category_index += 1
                q = random.choice(CHALLENGES[cat][ctype][diff])
                st.write(f"Speed Round - {ctype} ({diff}) in {cat}: {q} — 15 seconds")
                if st.button("Completed in time?"):
                    pts = POINTS[diff] + 30
                    player.score += pts
                    st.success(f"{player.name} earned {pts} pts (bonus +30)")
            elif bonus == "Wildcard Swap":
                other = random.choice([p for p in game.players if p is not player])
                st.write(f"Wildcard Swap: swap challenge with {other.name}")
    # Next turn
    if st.button("Next Turn"):
        game.round += 1
        st.session_state.spun = False
        st.experimental_rerun()
    # Leaderboard
    st.header("Leaderboard")
    for p in sorted(game.players, key=lambda x: -x.score):
        st.write(f"{p.name}: {p.score} pts")
    # Save/load
    save_path = st.text_input("Save game to file", value="game_save.json")
    if st.button("Save Game"):
        save_game(save_path)
    load_path = st.text_input("Load game from file", value="game_save.json")
    if st.button("Load Game"):
        load_game(load_path)
    st.markdown("---")
    st.write("Made with Streamlit. Refresh to restart.")
