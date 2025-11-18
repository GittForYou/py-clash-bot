"""
Arcane Rush Card Database
Contains all units, spells, heroes, and their stats
"""

from enum import Enum
from dataclasses import dataclass
from typing import List, Dict, Optional


class Race(Enum):
    """Unit races in Arcane Rush"""
    ORC = "Orc"
    ELF = "Elf"
    DWARF = "Dwarf"
    HUMAN = "Human"
    UNDEAD = "Undead"
    GOBLIN = "Goblin"
    NEUTRAL = "Neutral"


class CardType(Enum):
    """Types of cards"""
    UNIT = "Unit"
    SPELL = "Spell"
    HERO = "Hero"


class Rarity(Enum):
    """Card rarities"""
    COMMON = "Common"
    RARE = "Rare"
    EPIC = "Epic"
    LEGENDARY = "Legendary"


@dataclass
class Card:
    """Base card data"""
    name: str
    card_type: CardType
    race: Race
    rarity: Rarity
    cost: int
    attack: int = 0
    health: int = 0
    ability: str = ""
    synergies: List[Race] = None
    tier_rank: str = "B"  # S, A, B, C, D

    def __post_init__(self):
        if self.synergies is None:
            self.synergies = [self.race] if self.race != Race.NEUTRAL else []

    @property
    def power_rating(self) -> float:
        """Calculate overall power rating"""
        base_power = (self.attack + self.health) / max(1, self.cost)
        tier_multiplier = {"S": 1.5, "A": 1.2, "B": 1.0, "C": 0.8, "D": 0.6}
        return base_power * tier_multiplier.get(self.tier_rank, 1.0)


@dataclass
class Hero:
    """Hero data"""
    name: str
    race: Race
    ability: str
    ability_description: str
    synergies: List[Race]
    tier_rank: str = "B"


# =============================================================================
# HERO DATABASE
# =============================================================================

HEROES: Dict[str, Hero] = {
    "baron_grimsbane": Hero(
        name="Baron Grimsbane",
        race=Race.UNDEAD,
        ability="Death Echo",
        ability_description="Deals damage to all enemy units whenever an allied unit dies",
        synergies=[Race.UNDEAD],
        tier_rank="A"
    ),
    "orc_warchief": Hero(
        name="Orc Warchief",
        race=Race.ORC,
        ability="Battle Fury",
        ability_description="Increases attack of all Orc units",
        synergies=[Race.ORC],
        tier_rank="S"
    ),
    "elf_queen": Hero(
        name="Elf Queen",
        race=Race.ELF,
        ability="Nature's Blessing",
        ability_description="Heals allied Elf units each turn",
        synergies=[Race.ELF],
        tier_rank="A"
    ),
    "dwarf_king": Hero(
        name="Dwarf King",
        race=Race.DWARF,
        ability="Stone Skin",
        ability_description="Increases health of all Dwarf units",
        synergies=[Race.DWARF],
        tier_rank="A"
    ),
}


# =============================================================================
# UNIT DATABASE
# =============================================================================

UNITS: Dict[str, Card] = {
    # ORC UNITS
    "orc_warrior": Card(
        name="Orc Warrior",
        card_type=CardType.UNIT,
        race=Race.ORC,
        rarity=Rarity.COMMON,
        cost=3,
        attack=80,
        health=120,
        ability="Charge: Deals 20 extra damage on first attack",
        tier_rank="A"
    ),
    "orc_shaman": Card(
        name="Orc Shaman",
        card_type=CardType.UNIT,
        race=Race.ORC,
        rarity=Rarity.RARE,
        cost=4,
        attack=60,
        health=100,
        ability="Buff: +10 attack to all Orc allies",
        tier_rank="S"
    ),
    "orc_berserker": Card(
        name="Orc Berserker",
        card_type=CardType.UNIT,
        race=Race.ORC,
        rarity=Rarity.EPIC,
        cost=5,
        attack=120,
        health=80,
        ability="Rage: Gains +20 attack when damaged",
        tier_rank="A"
    ),

    # ELF UNITS
    "elf_archer": Card(
        name="Elf Archer",
        card_type=CardType.UNIT,
        race=Race.ELF,
        rarity=Rarity.COMMON,
        cost=3,
        attack=90,
        health=70,
        ability="Range: Can attack from back line",
        tier_rank="B"
    ),
    "elf_druid": Card(
        name="Elf Druid",
        card_type=CardType.UNIT,
        race=Race.ELF,
        rarity=Rarity.RARE,
        cost=4,
        attack=50,
        health=110,
        ability="Heal: Restores 30 HP to lowest health ally",
        tier_rank="A"
    ),
    "elf_ranger": Card(
        name="Elf Ranger",
        card_type=CardType.UNIT,
        race=Race.ELF,
        rarity=Rarity.EPIC,
        cost=5,
        attack=110,
        health=90,
        ability="Multishot: Attacks 2 enemies",
        tier_rank="S"
    ),

    # DWARF UNITS
    "dwarf_miner": Card(
        name="Dwarf Miner",
        card_type=CardType.UNIT,
        race=Race.DWARF,
        rarity=Rarity.COMMON,
        cost=2,
        attack=60,
        health=100,
        ability="Gold Rush: +1 gold when deployed",
        tier_rank="A"
    ),
    "dwarf_guard": Card(
        name="Dwarf Guard",
        card_type=CardType.UNIT,
        race=Race.DWARF,
        rarity=Rarity.COMMON,
        cost=3,
        attack=70,
        health=140,
        ability="Taunt: Enemies attack this unit first",
        tier_rank="B"
    ),
    "dwarf_engineer": Card(
        name="Dwarf Engineer",
        card_type=CardType.UNIT,
        race=Race.DWARF,
        rarity=Rarity.RARE,
        cost=4,
        attack=80,
        health=120,
        ability="Build Turret: Summons a defensive turret",
        tier_rank="A"
    ),

    # UNDEAD UNITS
    "skeleton": Card(
        name="Skeleton",
        card_type=CardType.UNIT,
        race=Race.UNDEAD,
        rarity=Rarity.COMMON,
        cost=1,
        attack=40,
        health=50,
        ability="Summon 2 units",
        tier_rank="B"
    ),
    "necromancer": Card(
        name="Necromancer",
        card_type=CardType.UNIT,
        race=Race.UNDEAD,
        rarity=Rarity.EPIC,
        cost=5,
        attack=70,
        health=100,
        ability="Raise Dead: Resurrects fallen allies",
        tier_rank="S"
    ),
    "vampire": Card(
        name="Vampire",
        card_type=CardType.UNIT,
        race=Race.UNDEAD,
        rarity=Rarity.LEGENDARY,
        cost=6,
        attack=130,
        health=110,
        ability="Lifesteal: Heals for 50% damage dealt",
        tier_rank="S"
    ),

    # GOBLIN UNITS
    "goblin": Card(
        name="Goblin",
        card_type=CardType.UNIT,
        race=Race.GOBLIN,
        rarity=Rarity.COMMON,
        cost=2,
        attack=70,
        health=60,
        ability="Quick: Attacks first",
        tier_rank="B"
    ),
    "goblin_bomber": Card(
        name="Goblin Bomber",
        card_type=CardType.UNIT,
        race=Race.GOBLIN,
        rarity=Rarity.RARE,
        cost=3,
        attack=100,
        health=50,
        ability="AOE: Damages all enemies in front",
        tier_rank="A"
    ),

    # HUMAN UNITS
    "knight": Card(
        name="Knight",
        card_type=CardType.UNIT,
        race=Race.HUMAN,
        rarity=Rarity.COMMON,
        cost=3,
        attack=85,
        health=110,
        ability="Shield: Blocks first 30 damage",
        tier_rank="B"
    ),
    "mage": Card(
        name="Mage",
        card_type=CardType.UNIT,
        race=Race.HUMAN,
        rarity=Rarity.RARE,
        cost=4,
        attack=100,
        health=80,
        ability="Magic: Deals spell damage",
        tier_rank="A"
    ),
    "paladin": Card(
        name="Paladin",
        card_type=CardType.UNIT,
        race=Race.HUMAN,
        rarity=Rarity.EPIC,
        cost=5,
        attack=90,
        health=130,
        ability="Divine Shield: Immune to first attack",
        tier_rank="S"
    ),
}


# =============================================================================
# SPELL DATABASE
# =============================================================================

SPELLS: Dict[str, Card] = {
    "fireball": Card(
        name="Fireball",
        card_type=CardType.SPELL,
        race=Race.NEUTRAL,
        rarity=Rarity.COMMON,
        cost=3,
        attack=150,
        ability="Deals 150 damage to target",
        tier_rank="A"
    ),
    "heal": Card(
        name="Heal",
        card_type=CardType.SPELL,
        race=Race.NEUTRAL,
        rarity=Rarity.COMMON,
        cost=2,
        health=100,
        ability="Restores 100 HP to target ally",
        tier_rank="B"
    ),
    "lightning_storm": Card(
        name="Lightning Storm",
        card_type=CardType.SPELL,
        race=Race.NEUTRAL,
        rarity=Rarity.EPIC,
        cost=5,
        attack=200,
        ability="Deals 200 damage to all enemies",
        tier_rank="S"
    ),
    "buff": Card(
        name="Buff",
        card_type=CardType.SPELL,
        race=Race.NEUTRAL,
        rarity=Rarity.RARE,
        cost=3,
        attack=50,
        ability="+50 attack to all allies this turn",
        tier_rank="A"
    ),
}


# =============================================================================
# SYNERGY BONUSES
# =============================================================================

SYNERGY_BONUSES = {
    Race.ORC: {
        2: {"attack": 10, "description": "+10 attack to all Orcs"},
        4: {"attack": 25, "description": "+25 attack to all Orcs"},
        6: {"attack": 50, "health": 25, "description": "+50 attack, +25 health to all Orcs"},
    },
    Race.ELF: {
        2: {"health": 15, "description": "+15 health to all Elves"},
        4: {"health": 35, "description": "+35 health to all Elves"},
        6: {"health": 70, "attack": 20, "description": "+70 health, +20 attack to all Elves"},
    },
    Race.DWARF: {
        2: {"health": 20, "description": "+20 health to all Dwarves"},
        4: {"health": 45, "description": "+45 health to all Dwarves"},
        6: {"health": 90, "description": "+90 health to all Dwarves"},
    },
    Race.UNDEAD: {
        2: {"ability": "resurrect_1", "description": "Resurrect 1 unit per battle"},
        4: {"ability": "resurrect_2", "description": "Resurrect 2 units per battle"},
        6: {"ability": "resurrect_all", "description": "Resurrect all units once"},
    },
    Race.GOBLIN: {
        2: {"speed": 1, "description": "All Goblins attack first"},
        4: {"speed": 2, "attack": 15, "description": "+15 attack, attacks first"},
        6: {"speed": 3, "attack": 35, "description": "+35 attack, double attacks"},
    },
    Race.HUMAN: {
        2: {"versatile": 10, "description": "+10 to all stats"},
        4: {"versatile": 25, "description": "+25 to all stats"},
        6: {"versatile": 50, "description": "+50 to all stats"},
    },
}


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def get_all_cards() -> Dict[str, Card]:
    """Get all cards (units + spells)"""
    return {**UNITS, **SPELLS}


def get_card_by_name(name: str) -> Optional[Card]:
    """Get card by name"""
    all_cards = get_all_cards()
    return all_cards.get(name.lower().replace(" ", "_"))


def get_cards_by_race(race: Race) -> List[Card]:
    """Get all cards of a specific race"""
    return [card for card in get_all_cards().values() if card.race == race]


def get_cards_by_tier(tier: str) -> List[Card]:
    """Get all cards of a specific tier"""
    return [card for card in get_all_cards().values() if card.tier_rank == tier]


def get_cards_by_cost(cost: int) -> List[Card]:
    """Get all cards at a specific cost"""
    return [card for card in get_all_cards().values() if card.cost == cost]


if __name__ == "__main__":
    # Test the database
    print(f"Total cards: {len(get_all_cards())}")
    print(f"Total units: {len(UNITS)}")
    print(f"Total spells: {len(SPELLS)}")
    print(f"Total heroes: {len(HEROES)}")

    print("\n--- S-Tier Cards ---")
    for card in get_cards_by_tier("S"):
        print(f"{card.name} ({card.race.value}) - Cost: {card.cost}, Power: {card.power_rating:.2f}")
