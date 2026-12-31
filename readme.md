# ⚔️ Tactical Grid Duel

> *A dark-fantasy, turn-based tactical grid RPG built with Python/Pygame & HTML5 Canvas — featuring BFS reachability, live A* path previews, line-of-sight AI, procedural SFX, and a single-round stun combat system.\*

<p align="center"> <a href="https://anzuman-ara.github.io/Tactical_Grid_Duel_game/"><strong>▶️ PLAY LIVE IN BROWSER</strong></a> &nbsp;·&nbsp; <a href="./tactical_duel_preview.mp4"><strong>🎬 Watch Full MP4</strong></a> &nbsp;·&nbsp; <a href="#-run-locally-python--pygame"><strong>🖥️ Run Desktop Edition</strong></a> </p>

<p align="center"> <img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white" alt="Python 3.9+" /> <img src="https://img.shields.io/badge/Pygame-2.5%2B-2ea44f" alt="Pygame 2.5+" /> <img src="https://img.shields.io/badge/Web%20Edition-HTML5%20Canvas-E34F26?logo=html5&logoColor=white" alt="HTML5 Canvas" /> <img src="https://img.shields.io/badge/AI-BFS%20%7C%20A\*%20%7C%20LOS-8b5cf6" alt="AI Algorithms" /> </p>

---

## 🎬 Gameplay Preview

<p align="center"> <img src="./tactical_duel_preview.gif" alt="Tactical Grid Duel Gameplay Preview" width="820" /> </p>

<p align="center"> <em>Animated Main Menu → BFS reachable tiles & golden A\* hover path → Melee CRIT & single-round Stun → Ranged arrow trajectory → Stage 2: Ember Sanctum</em> <br /> <a href="./tactical_duel_preview.mp4">Download / watch <code>tactical_duel_preview.mp4</code></a> </p>

---

## ✨ What Makes It Stand Out

* **Zero-Asset Procedural Visuals & Audio** — Hand-crafted dark-fantasy sprites, ambient drifting motes, hop-arc movement, squash-and-stretch physics, hitstop freeze frames, screen shake, particle bursts, trailing HP bars, and synthesized SFX with no external assets required.
* **Role-Based Tactical AI** —
  * **Archers & Snipers** kite at range (`2–4` / `2–5` tiles) and validate **Bresenham-style line of sight** before firing.
  * **Berserkers & Warlords** rush down the Knight and trigger **Blood Rage (`+3 ATK` & crit chance)** at `≤ 50% HP`.
* **Single-Round Stun System** — Every surviving enemy struck by Sir Knight is **stunned for that round only** (orbiting gold stars + `STUN` badge), rewarding smart target selection while other enemies still act normally.
* **Two-Stage Progression** — Clearing **Stage 1: Ruined Courtyard** restores `+20 HP`, grants `+1 Heal Potion`, and unlocks **Stage 2: Ember Sanctum** *(no skipping straight to Stage 2 from the menu)*.
* **Dual Edition** — Shipped with both the full **Python/Pygame desktop game** (`tactical_duel.py`) and a self-contained **HTML5 Canvas web build** (`index.html`) hosted on GitHub Pages.

---

## 🗺️ Stages & Unit Roster

| Stage | Arena | Obstacles | Enemy Roster |
| :--- | :--- | :---: | :--- |
| **Stage 1** | **Ruined Courtyard** | 8 stone pillars | Goblin Archer (`A`), Goblin Berserker (`B`) |
| **Stage 2** | **Ember Sanctum** *(unlocked after Stage 1)* | 10 ember pillars | Goblin Sniper (`S`, Elite), Goblin Warlord (`W`, Elite), Goblin Archer (`A`) |

| Unit | Label | HP | ATK | Move | Range | Special |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Sir Knight** *(Player)* | `K` | 55 | 16 | 3 | 1 | **22% Crit** (1.5× DMG), **Shield Stance** (-50% DMG), **3 Heal Potions** (+18 HP) |
| **Goblin Archer** | `A` | 26 | 9 | 3 | 4 | Ranged LOS kite AI |
| **Goblin Berserker** | `B` | 34 | 12 | 3 | 1 | **Blood Rage** (`+3 ATK` at ≤50% HP) |
| **Goblin Sniper** *(Elite)* | `S` | 24 | 11 | 3 | 5 | Long-range LOS kite AI |
| **Goblin Warlord** *(Elite)* | `W` | 42 | 14 | 3 | 1 | **Blood Rage** (`+3 ATK` at ≤50% HP) |

---

## 🎮 Controls

| Action | Input |
| :--- | :--- |
| **Move** | Click any glowing **blue tile** *(golden A\* path preview on hover)* |
| **Stay / Skip Move** | `SPACE` or **Stay** button |
| **Attack** | Click a highlighted **red enemy**, press `A`, or click **Attack** |
| **Defend** | `D` *(halves incoming damage for 1 turn)* |
| **Heal Potion** | `H` *(restores +18 HP)* |
| **Restart Stage** | `R` |
| **Toggle Audio** | `M` |
| **Return to Menu** | `TAB` *(and `ESC` / `Q` in Web Edition)* |
| **Quit Game** | `ESC`, `Q`, or **Exit** button *(Desktop Edition)* |

---

## 🖥️ Run Locally (Python + Pygame)

```bash
git clone https://github.com/Anzuman-Ara/Tactical_Grid_Duel_game.git
cd Tactical_Grid_Duel_game
pip install -r requirements.txt
python tactical_duel.py
```

---

## 🌐 Live Browser Demo

Play instantly in your browser via GitHub Pages (no installation required):

👉 **[https://anzuman-ara.github.io/Tactical_Grid_Duel_game/](https://www.google.com/search?q=https%3A%2F%2Fanzuman-ara.github.io%2FTactical_Grid_Duel_game%2F)**

---

## 📁 Project Structure

```text
├── index.html                        # Self-contained HTML5 Canvas web build (GitHub Pages)
├── tactical_duel.py                  # Complete Python/Pygame desktop game (60 FPS)
├── tactical_duel_preview.gif         # Autoplaying README gameplay preview
├── tactical_duel_preview.mp4         # Full MP4 gameplay preview video
├── requirements.txt                  # Python dependency (pygame>=2.5.0)
├── Tactical_Duel_Project_Report.pdf  # Technical CSE project report (optional)
└── README.md                         # Project documentation
```

---

## 🧠 Technical Highlights

* **BFS Reachability** — Computes exact obstacle-aware movement tiles in real time.
* **A\* Shortest Path** — Live hover path preview & enemy step-by-step navigation.
* **Bresenham-Style LOS** — Checks pillar occlusion for Goblin Archer & Sniper shots.
* **Decoupled 60 FPS Loop** — Delta-time kinematics, hitstop freeze frames, spring-damper recoil, and procedural audio synthesis.
