# Arcane Rush Addon - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Install Dependencies

```bash
cd arcane_rush_addon
pip install -r requirements.txt
```

### Step 2: Run in Test Mode (See It Working!)

```bash
python main.py --test
```

This will launch the overlay with **mock data** so you can see how it works without needing the game!

### Step 3: Try the Individual Components

Test each system separately:

```bash
# Test synergy calculator
python decision/synergy_engine.py

# Test recommendation engine
python decision/recommender.py

# Test win probability
python decision/probability.py

# Test overlay window
python overlay/window.py
```

## 📊 What You'll See

The overlay displays:

```
⚔ ARCANE RUSH ADVISOR ⚔
────────────────────────────
Team: 5 units | Power: 234.5 | Gold: 10g

SYNERGIES
▰▰▰▱▱▱▱ Orc (3/6) - +25 attack
▰▰▱▱▱▱▱ Elf (2/4) - +15 health

SHOP RECOMMENDATIONS
1. ⭐⭐⭐ Orc Berserker (5g)
   Orc | 120/80 | A-tier
   🔥 Unlocks Orc synergy tier 2!

2. ⭐⭐ Elf Druid (4g)
   Elf | 50/110 | A-tier
   ✓ Strengthens Elf synergy (2→3)

WIN CHANCE
✓ STRONG
67.5%
Good position
```

## 🎮 Using With Real Game

### For Live Detection (TODO):

The detection system is **built but needs your help**:

1. **Take screenshots** of your Arcane Rush game:
   - Shop screen
   - Your team/board
   - Gold counter
   - Round indicator

2. **Place reference images** in:
   ```
   detection/reference_images/
   ├── shop_cards/       # Card images from shop
   ├── ui_elements/      # UI buttons, indicators
   └── board_units/      # Units on board
   ```

3. **Run the scraper** to get card data:
   ```bash
   cd data
   python wiki_scraper.py
   python import_scraped_data.py arcane_rush_cards.json
   ```

4. **Launch addon**:
   ```bash
   python main.py
   ```

## 🎯 Controls

- **H** - Hide/Show overlay
- **R** - Force refresh
- **Q** or **ESC** - Quit

## 🔧 Customization

Edit `main.py` to change:

```python
# Update frequency
self.update_interval_ms = 2000  # milliseconds

# Recommendation weights (in recommender.py)
self.SYNERGY_WEIGHT = 0.40
self.POWER_WEIGHT = 0.30
self.EFFICIENCY_WEIGHT = 0.20
self.TIER_WEIGHT = 0.10
```

## 📦 Adding Cards

Edit `data/card_database.py`:

```python
"your_card": Card(
    name="Your Card Name",
    card_type=CardType.UNIT,
    race=Race.ORC,  # or ELF, DWARF, HUMAN, UNDEAD, NINJA, PIRATE
    rarity=Rarity.RARE,
    cost=4,
    attack=100,
    health=80,
    ability="Does something cool",
    tier_rank="A"  # S, A, B, C, or D
),
```

## 🐛 Troubleshooting

### "No module named 'PyQt5'"
```bash
pip install PyQt5
```

### "mss not found"
```bash
pip install mss
```

### Overlay not showing
- Check if it's hidden behind game (press H)
- Try running as admin/sudo
- Make sure PyQt5 is properly installed

### Cards not detected
- You need to implement the detection (see DEVELOPMENT.md)
- Or run in `--test` mode to see it working with mock data

## 🎓 Next Steps

1. **Populate card database** - Add real Arcane Rush cards
2. **Train detection** - Add reference images for card matching
3. **Tune weights** - Adjust recommendation scoring to your playstyle
4. **Share your data** - Help others by sharing card stats and images

## 💡 Tips

- **Early game**: Focus on team_size_score (build your army)
- **Mid game**: Focus on synergies (get to tier 2 bonuses)
- **Late game**: Focus on power and tier quality (S-tier cards)

## 🤝 Contributing

Found card stats? Know the meta? Share your knowledge:

1. Add cards to `card_database.py`
2. Update tier rankings
3. Improve synergy calculations
4. Add reference images

## 📝 Current Status

✅ **Working:**
- Synergy calculation engine
- Recommendation algorithm
- Win probability calculator
- Overlay UI
- All math and decision logic

⏳ **Needs Work:**
- Card detection (need reference images)
- OCR for gold/stats
- Game window detection
- Card database (using placeholders)

🎮 **But you can test everything with mock data right now!**

---

**Run `python main.py --test` to see it in action!**
