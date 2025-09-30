# Dare_Game — Truth or Dare: Challenge Arena

A small interactive CLI and web app implementation of the "Truth or Dare: Challenge Arena" game described by the user. Supports interactive CLI, simulated mode, and a beautiful Streamlit UI.

Files
- `dare_game.py` — Main CLI script. Run interactively or with `--simulate` for a fast demo.
- `dare_game_ui.py` — Modern web UI (Streamlit). Stunning, interactive, and easy to use.

Quick start

## CLI

1. Make the script executable:

```bash
chmod +x dare_game.py
```

2. Run a simulated 8-round game with 4 players (no prompts):

```bash
./dare_game.py --simulate --players 4 --rounds 8
```

3. Or run interactively:

```bash
./dare_game.py
```

## Web UI (Stunning Streamlit)

1. Install Streamlit (if not already):

```bash
pip install streamlit
```

2. Run the UI:

```bash
streamlit run dare_game_ui.py
```

3. Open the provided local URL in your browser.

Features
- Player setup, challenge wheel, category rotation, bonus rounds, team challenges, power-ups, and leaderboard.
- Save/load game state from file.
- All rules and challenge decks from the spec are implemented.

Notes
- The implementation follows the scoring rules, category rotation, bonus rounds every 4th round, team challenges, and power-ups as a playable prototype.
- This is a local prototype — no networking or secret storage is used.

Next steps (optional enhancements):
- Add persistence (save / load game state).
- Expand the challenge decks or load them from JSON/YAML files.
- Add remote multiplayer or mobile support.

Enjoy!