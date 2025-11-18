"""
Arcane Rush Synergy Calculation Engine
Calculates race bonuses, team synergies, and combo values
"""

from typing import List, Dict, Tuple
from collections import Counter
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from data.card_database import Card, Race, SYNERGY_BONUSES, get_card_by_name


class SynergyEngine:
    """Calculates synergies and race bonuses for card teams"""

    def __init__(self):
        self.synergy_bonuses = SYNERGY_BONUSES

    def calculate_team_synergies(self, team: List[str]) -> Dict[Race, Tuple[int, str, Dict]]:
        """
        Calculate all active synergies for a team

        Args:
            team: List of card names in the team

        Returns:
            Dict mapping Race -> (count, description, bonuses)
            Example: {Race.ORC: (4, "+25 attack to all Orcs", {"attack": 25})}
        """
        # Count races in team
        race_counts = self._count_races(team)

        # Calculate active synergies
        active_synergies = {}
        for race, count in race_counts.items():
            if race in self.synergy_bonuses:
                # Get highest active synergy tier
                synergy_data = self._get_active_synergy_tier(race, count)
                if synergy_data:
                    active_synergies[race] = (count, synergy_data['description'], synergy_data)

        return active_synergies

    def _count_races(self, team: List[str]) -> Dict[Race, int]:
        """Count how many of each race are in team"""
        races = []
        for card_name in team:
            card = get_card_by_name(card_name)
            if card and card.race != Race.NEUTRAL:
                races.append(card.race)

        return dict(Counter(races))

    def _get_active_synergy_tier(self, race: Race, count: int) -> Dict:
        """Get the highest active synergy tier for a race"""
        if race not in self.synergy_bonuses:
            return {}

        # Get all tiers for this race
        tiers = self.synergy_bonuses[race]

        # Find highest tier that we meet the requirement for
        active_tier = {}
        for required_count, bonus_data in sorted(tiers.items()):
            if count >= required_count:
                active_tier = bonus_data
            else:
                break

        return active_tier

    def calculate_synergy_score(self, card: Card, current_team: List[str]) -> float:
        """
        Calculate how much synergy value a card adds to current team

        Args:
            card: Card to evaluate
            current_team: Current team composition

        Returns:
            Synergy score (0-100, higher is better)
        """
        # Get current synergies
        current_synergies = self.calculate_team_synergies(current_team)

        # Get synergies with this card added
        team_with_card = current_team + [card.name]
        new_synergies = self.calculate_team_synergies(team_with_card)

        # Calculate improvement
        score = 0.0

        # Check if card unlocks new synergy tier
        for race, (new_count, description, bonuses) in new_synergies.items():
            current_data = current_synergies.get(race)

            if current_data is None:
                # New race synergy started
                score += 20.0
            else:
                current_count, current_desc, current_bonuses = current_data

                # Check if we reached a new tier
                if description != current_desc:
                    # Unlocked new tier!
                    score += 40.0
                elif new_count > current_count:
                    # Progressing towards next tier
                    score += 15.0

        # Bonus for matching existing strong synergies
        race_counts = self._count_races(current_team)
        if card.race in race_counts and race_counts[card.race] >= 3:
            score += 25.0  # Reinforce strong synergy

        # Penalty for spreading thin
        if len(race_counts) >= 3 and card.race not in race_counts:
            score -= 15.0  # Don't dilute focus

        return max(0.0, min(100.0, score))

    def get_next_synergy_breakpoints(self, team: List[str]) -> Dict[Race, Tuple[int, str]]:
        """
        Get the next synergy breakpoint for each race

        Args:
            team: Current team

        Returns:
            Dict mapping Race -> (cards_needed, next_bonus_description)
        """
        race_counts = self._count_races(team)
        breakpoints = {}

        for race, bonuses_by_tier in self.synergy_bonuses.items():
            current_count = race_counts.get(race, 0)

            # Find next tier
            for required_count in sorted(bonuses_by_tier.keys()):
                if required_count > current_count:
                    cards_needed = required_count - current_count
                    description = bonuses_by_tier[required_count]['description']
                    breakpoints[race] = (cards_needed, description)
                    break

        return breakpoints

    def calculate_team_power(self, team: List[str]) -> float:
        """
        Calculate total team power including synergies

        Args:
            team: List of card names

        Returns:
            Total team power rating
        """
        base_power = 0.0
        synergies = self.calculate_team_synergies(team)

        # Sum base card power
        for card_name in team:
            card = get_card_by_name(card_name)
            if card:
                base_power += card.power_rating

        # Add synergy bonuses
        synergy_multiplier = 1.0
        for race, (count, description, bonuses) in synergies.items():
            # Synergy bonuses add to overall power
            if 'attack' in bonuses:
                base_power += bonuses['attack'] * count * 0.5
            if 'health' in bonuses:
                base_power += bonuses['health'] * count * 0.3
            if 'versatile' in bonuses:
                base_power += bonuses['versatile'] * count * 0.4

            # Special abilities provide multipliers
            if 'ability' in bonuses:
                synergy_multiplier += 0.15

        return base_power * synergy_multiplier

    def get_synergy_recommendations(self, team: List[str]) -> List[Tuple[Race, int, str]]:
        """
        Get recommendations for which races to prioritize

        Args:
            team: Current team

        Returns:
            List of (Race, priority_score, reason) sorted by priority
        """
        race_counts = self._count_races(team)
        breakpoints = self.get_next_synergy_breakpoints(team)
        recommendations = []

        for race, (cards_needed, next_bonus) in breakpoints.items():
            current_count = race_counts.get(race, 0)

            # Calculate priority score
            priority = 0

            # Close to breakpoint = high priority
            if cards_needed == 1:
                priority += 50
            elif cards_needed == 2:
                priority += 30
            elif cards_needed == 3:
                priority += 15

            # Already invested = higher priority
            priority += current_count * 5

            # Build reason string
            if cards_needed == 1:
                reason = f"Next synergy in 1 card! ({next_bonus})"
            else:
                reason = f"Next synergy in {cards_needed} cards ({next_bonus})"

            recommendations.append((race, priority, reason))

        # Sort by priority
        recommendations.sort(key=lambda x: x[1], reverse=True)

        return recommendations


def format_synergy_display(synergies: Dict[Race, Tuple[int, str, Dict]]) -> str:
    """
    Format synergies for display

    Args:
        synergies: Output from calculate_team_synergies()

    Returns:
        Formatted string for display
    """
    if not synergies:
        return "No active synergies"

    lines = []
    for race, (count, description, bonuses) in synergies.items():
        # Create progress bar
        next_tier = None
        for required in sorted(SYNERGY_BONUSES.get(race, {}).keys()):
            if required > count:
                next_tier = required
                break

        if next_tier:
            progress = "▰" * count + "▱" * (next_tier - count)
            line = f"{progress} {race.value} ({count}/{next_tier}) - {description}"
        else:
            line = f"✓ {race.value} ({count}) - {description} [MAX]"

        lines.append(line)

    return "\n".join(lines)


if __name__ == "__main__":
    # Test the synergy engine
    engine = SynergyEngine()

    # Test team
    test_team = ["orc_warrior", "orc_shaman", "orc_berserker", "elf_archer"]

    print("=== Synergy Engine Test ===\n")
    print(f"Team: {', '.join(test_team)}\n")

    # Calculate synergies
    synergies = engine.calculate_team_synergies(test_team)
    print("Active Synergies:")
    print(format_synergy_display(synergies))

    # Team power
    power = engine.calculate_team_power(test_team)
    print(f"\nTeam Power: {power:.2f}")

    # Recommendations
    print("\nRecommendations:")
    for race, priority, reason in engine.get_synergy_recommendations(test_team):
        print(f"  [{priority:3d}] {race.value}: {reason}")

    # Test adding a card
    print("\n--- Testing Card Addition ---")
    from data.card_database import get_card_by_name
    test_card = get_card_by_name("orc_berserker")
    if test_card:
        score = engine.calculate_synergy_score(test_card, test_team)
        print(f"Adding another Orc Berserker: Synergy score = {score:.1f}")
