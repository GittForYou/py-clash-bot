"""
Import scraped card data into the card database format
Converts JSON from wiki_scraper.py into card_database.py format
"""

import json
import sys
from pathlib import Path


def load_scraped_data(json_file: str) -> dict:
    """Load scraped JSON data"""
    with open(json_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def normalize_race(race_str: str) -> str:
    """Normalize race string to match our enum"""
    race_map = {
        'orc': 'ORC',
        'elf': 'ELF',
        'dwarf': 'DWARF',
        'human': 'HUMAN',
        'undead': 'UNDEAD',
        'ninja': 'NINJA',
        'pirate': 'PIRATE',
        'demon': 'DEMON',
        'yeti': 'YETI',
        'neutral': 'NEUTRAL',
    }
    return race_map.get(race_str.lower(), 'NEUTRAL')


def normalize_rarity(rarity_str: str) -> str:
    """Normalize rarity string"""
    rarity_map = {
        'common': 'COMMON',
        'rare': 'RARE',
        'epic': 'EPIC',
        'legendary': 'LEGENDARY',
    }
    return rarity_map.get(rarity_str.lower(), 'COMMON')


def generate_python_code(cards: dict) -> str:
    """Generate Python code for card database"""

    units = []
    spells = []
    heroes = []

    for card_name, card_data in cards.items():
        # Determine card type
        card_type = card_data.get('type', 'unit').lower()

        # Extract fields
        name = card_data.get('name', card_name)
        cost = card_data.get('cost', 3)
        attack = card_data.get('attack', card_data.get('damage', 0))
        health = card_data.get('health', card_data.get('hp', 0))
        ability = card_data.get('ability', card_data.get('effect', ''))
        race = normalize_race(card_data.get('race', card_data.get('faction', 'neutral')))
        rarity = normalize_rarity(card_data.get('rarity', 'common'))
        dealer = card_data.get('dealer', 'unknown')

        # Generate variable name
        var_name = card_name.lower().replace(' ', '_').replace("'", '').replace('-', '_')

        # Generate Card object
        card_code = f'''    "{var_name}": Card(
        name="{name}",
        card_type=CardType.UNIT,
        race=Race.{race},
        rarity=Rarity.{rarity},
        cost={cost},
        attack={attack},
        health={health},
        ability="{ability}",
        tier_rank="B"  # TODO: Set tier based on meta
    ),'''

        if 'hero' in card_type or dealer:
            heroes.append((var_name, card_code))
        elif 'spell' in card_type or 'magic' in card_type:
            spells.append((var_name, card_code))
        else:
            units.append((var_name, card_code))

    # Build the Python code
    code = '"""\nAuto-generated card database from scraped wiki data\n"""\n\n'
    code += 'from card_database import Card, CardType, Race, Rarity\n\n'

    if units:
        code += '# =============================================================================\n'
        code += '# UNITS (Auto-generated from wiki scrape)\n'
        code += '# =============================================================================\n\n'
        code += 'SCRAPED_UNITS = {\n'
        for var_name, card_code in units:
            code += card_code + '\n'
        code += '}\n\n'

    if spells:
        code += '# =============================================================================\n'
        code += '# SPELLS (Auto-generated from wiki scrape)\n'
        code += '# =============================================================================\n\n'
        code += 'SCRAPED_SPELLS = {\n'
        for var_name, card_code in spells:
            code += card_code + '\n'
        code += '}\n\n'

    if heroes:
        code += '# =============================================================================\n'
        code += '# HEROES (Auto-generated from wiki scrape)\n'
        code += '# =============================================================================\n\n'
        code += 'SCRAPED_HEROES = {\n'
        for var_name, card_code in heroes:
            code += card_code + '\n'
        code += '}\n\n'

    code += '\n# Merge into main database\n'
    code += '# Copy these dictionaries into card_database.py or import them\n'

    return code


def main():
    """Main import function"""
    if len(sys.argv) < 2:
        print("Usage: python import_scraped_data.py <scraped_json_file>")
        print("Example: python import_scraped_data.py arcane_rush_cards.json")
        sys.exit(1)

    json_file = sys.argv[1]

    if not Path(json_file).exists():
        print(f"Error: File '{json_file}' not found")
        sys.exit(1)

    print(f"Loading scraped data from {json_file}...")
    cards = load_scraped_data(json_file)
    print(f"Loaded {len(cards)} cards")

    print("\nGenerating Python code...")
    code = generate_python_code(cards)

    output_file = "scraped_cards_generated.py"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(code)

    print(f"\nGenerated card database code saved to: {output_file}")
    print("\nNext steps:")
    print("1. Review the generated file")
    print("2. Merge the SCRAPED_* dictionaries into card_database.py")
    print("3. Update tier_rank values based on meta knowledge")
    print("4. Verify race and rarity assignments")


if __name__ == "__main__":
    main()
