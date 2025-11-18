# Arcane Rush Decision & Odds Addon

A WoW-style overlay addon for Arcane Rush that uses OpenCV to detect cards and provide real-time recommendations, synergy calculations, and win probability estimates.

## Features

- 🎯 **Card Detection**: Automatically identifies cards in the shop using OpenCV
- 📊 **Synergy Calculator**: Tracks race bonuses and team composition
- 💡 **Smart Recommendations**: Suggests best cards to buy based on your current team
- 🎲 **Win Probability**: Estimates your chances based on team power and synergies
- 👁️ **Transparent Overlay**: Non-intrusive HUD that displays over the game
- 🔄 **Real-time Updates**: Continuously analyzes game state

## Installation

### Step 1: Install Python Dependencies

```bash
cd arcane_rush_addon
pip install -r requirements.txt
```

### Step 2: Install Tesseract OCR (for reading gold/stats)

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr
```

**macOS:**
```bash
brew install tesseract
```

**Windows:**
Download from: https://github.com/UB-Mannheim/tesseract/wiki

### Step 3: Scrape Card Database

Since the official wiki is the only source of card data, you need to scrape it:

```bash
cd data

# Option 1: Auto-discover dealers and scrape everything
python wiki_scraper.py

# Option 2: Just discover dealer names first
python wiki_scraper.py discover
```

This will create `arcane_rush_cards.json` with all card data.

### Step 4: Import Scraped Data

```bash
python import_scraped_data.py arcane_rush_cards.json
```

This generates `scraped_cards_generated.py` that you can merge into `card_database.py`.

## Usage

### Running the Addon

```bash
python main.py
```

The overlay will appear over your game window showing:
- Current team synergies
- Shop card recommendations
- Win probability
- Suggested purchases

### Manual Card Database Updates

If scraping doesn't work or you want to add cards manually, edit `data/card_database.py`:

```python
"orc_warrior": Card(
    name="Orc Warrior",
    card_type=CardType.UNIT,
    race=Race.ORC,
    rarity=Rarity.COMMON,
    cost=3,
    attack=80,
    health=120,
    ability="Charge: Deals 20 extra damage on first attack",
    tier_rank="A"  # S, A, B, C, D
),
```

## Architecture

```
arcane_rush_addon/
├── detection/              # OpenCV card detection
│   ├── image_rec.py       # Template matching
│   ├── card_detection.py  # Shop card identification
│   ├── ocr.py             # Text/number reading
│   └── reference_images/  # Card templates
├── decision/              # Decision engine
│   ├── synergy_engine.py  # Race combo calculator
│   ├── tier_list.py       # Card rankings
│   ├── probability.py     # Win chance estimator
│   └── recommender.py     # Purchase advisor
├── overlay/               # UI overlay
│   ├── window.py          # Transparent window
│   └── ui_elements.py     # HUD components
├── data/                  # Card database
│   ├── card_database.py   # Main card data
│   ├── wiki_scraper.py    # Scraper tool
│   └── import_scraped_data.py
└── main.py                # Entry point
```

## How It Works

### 1. Card Detection (OpenCV)

Based on the Clash Royale bot's detection system:

```python
# Template matching for UI elements
coords = find_image(screenshot, "shop_button", threshold=0.88)

# Color histogram matching for cards
color_data = extract_card_corners(shop_card_image)
card_name = match_against_database(color_data)
```

### 2. Synergy Calculation

```python
team = ["orc_warrior", "orc_shaman", "orc_berserker", "elf_archer"]
synergies = calculate_synergies(team)
# Returns: {Race.ORC: (3, "+25 attack"), Race.ELF: (1, "No bonus")}
```

### 3. Recommendation Engine

```python
def recommend_purchase(shop_cards, current_team, gold):
    for card in shop_cards:
        synergy_score = calc_synergy_value(card, current_team)
        power_score = card.power_rating
        cost_efficiency = power_score / card.cost

        total_score = weighted_average(synergy_score, power_score, cost_efficiency)

    return sorted_by_score(shop_cards)
```

### 4. Overlay Display

```
┌─────────────────────────────────┐
│ SYNERGIES                       │
│ ▰▰▰▰▰▱▱ Orc (5/7) +25 ATK      │
│ ▰▰▱▱▱▱▱ Elf (2/4) +15 HP       │
│                                 │
│ SHOP RECOMMENDATIONS            │
│ ⭐⭐⭐ Orc Berserker             │
│   Cost: 5g | Synergy: 92%       │
│   Completes Orc (6/7)!          │
│                                 │
│ ⭐⭐ Elf Druid                   │
│   Cost: 4g | Synergy: 68%       │
│                                 │
│ WIN PROBABILITY: 67%            │
└─────────────────────────────────┘
```

## Configuration

Edit `config.py` (to be created) for:
- Overlay position and size
- Detection thresholds
- Tier list preferences
- Hotkeys to toggle overlay

## Troubleshooting

### Cards Not Detected
- Run calibration to update card color signatures
- Ensure game is at correct resolution
- Check that emulator/window is visible

### Overlay Not Showing
- Check if game window is focused
- Verify PyQt5 installation
- Try running with admin/sudo if needed

### Wrong Recommendations
- Update tier rankings in card_database.py
- Adjust synergy weights in synergy_engine.py
- Report issues with examples

## Contributing Card Data

Since the devs are "like ghosts" and card data is hard to find:

1. **Take screenshots** of cards you encounter
2. **Note the stats**: name, cost, attack, health, ability
3. **Add to database**: Edit `card_database.py`
4. **Share**: Submit PR or share in community

## Credits

Based on the OpenCV detection system from [py-clash-bot](https://github.com/pyclashbot/py-clash-bot)

## License

MIT License - See LICENSE file
