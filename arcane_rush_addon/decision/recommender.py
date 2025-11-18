"""
Arcane Rush Recommendation Engine
Analyzes shop cards and recommends best purchases
"""

from typing import List, Dict, Tuple, Optional
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from data.card_database import Card, get_card_by_name, get_all_cards
from decision.synergy_engine import SynergyEngine


class RecommendationEngine:
    """Recommends which cards to buy from shop"""

    def __init__(self):
        self.synergy_engine = SynergyEngine()

        # Weighting factors (can be tuned)
        self.SYNERGY_WEIGHT = 0.40
        self.POWER_WEIGHT = 0.30
        self.EFFICIENCY_WEIGHT = 0.20
        self.TIER_WEIGHT = 0.10

    def recommend_purchases(
        self,
        shop_cards: List[str],
        current_team: List[str],
        available_gold: int,
        max_team_size: int = 10,
    ) -> List[Tuple[str, float, Dict[str, float]]]:
        """
        Recommend which cards to buy from shop

        Args:
            shop_cards: List of card names in shop
            current_team: Current team composition
            available_gold: Gold available for purchases
            max_team_size: Maximum team size (default 10)

        Returns:
            List of (card_name, total_score, score_breakdown) sorted by score
            score_breakdown contains individual component scores
        """
        recommendations = []

        for card_name in shop_cards:
            card = get_card_by_name(card_name)
            if not card:
                continue

            # Skip if can't afford
            if card.cost > available_gold:
                continue

            # Skip if team is full (unless this would replace something)
            if len(current_team) >= max_team_size:
                continue

            # Calculate scores
            synergy_score = self.synergy_engine.calculate_synergy_score(card, current_team)
            power_score = self._calculate_power_score(card)
            efficiency_score = self._calculate_efficiency_score(card)
            tier_score = self._calculate_tier_score(card)

            # Calculate weighted total
            total_score = (
                synergy_score * self.SYNERGY_WEIGHT +
                power_score * self.POWER_WEIGHT +
                efficiency_score * self.EFFICIENCY_WEIGHT +
                tier_score * self.TIER_WEIGHT
            )

            # Store breakdown for transparency
            breakdown = {
                'synergy': synergy_score,
                'power': power_score,
                'efficiency': efficiency_score,
                'tier': tier_score,
            }

            recommendations.append((card_name, total_score, breakdown))

        # Sort by total score (highest first)
        recommendations.sort(key=lambda x: x[1], reverse=True)

        return recommendations

    def _calculate_power_score(self, card: Card) -> float:
        """
        Calculate raw power score (0-100)

        Based on card's base stats and power rating
        """
        # Normalize power rating to 0-100 scale
        # Typical power ratings range from 10-80
        normalized = (card.power_rating / 80.0) * 100
        return max(0.0, min(100.0, normalized))

    def _calculate_efficiency_score(self, card: Card) -> float:
        """
        Calculate cost efficiency score (0-100)

        Higher score for better stats-per-cost ratio
        """
        if card.cost == 0:
            return 100.0

        # Calculate stats per gold
        stats_total = card.attack + card.health
        efficiency = (stats_total / card.cost) / 100.0  # Normalize

        # Convert to 0-100 scale
        score = efficiency * 100
        return max(0.0, min(100.0, score))

    def _calculate_tier_score(self, card: Card) -> float:
        """
        Calculate tier ranking score (0-100)

        Based on meta tier list
        """
        tier_scores = {
            'S': 100.0,
            'A': 80.0,
            'B': 60.0,
            'C': 40.0,
            'D': 20.0,
        }
        return tier_scores.get(card.tier_rank, 60.0)

    def get_recommendation_reasons(
        self,
        card: Card,
        current_team: List[str],
        breakdown: Dict[str, float],
    ) -> List[str]:
        """
        Generate human-readable reasons for recommendation

        Args:
            card: Card being recommended
            current_team: Current team
            breakdown: Score breakdown from recommend_purchases

        Returns:
            List of reason strings
        """
        reasons = []

        # Synergy reasons
        if breakdown['synergy'] >= 40:
            synergies = self.synergy_engine.calculate_team_synergies(current_team + [card.name])
            current_synergies = self.synergy_engine.calculate_team_synergies(current_team)

            for race, (count, desc, bonuses) in synergies.items():
                if race not in current_synergies or current_synergies[race][1] != desc:
                    reasons.append(f"🔥 Unlocks {race.value} synergy: {desc}")
                    break

        elif breakdown['synergy'] >= 20:
            race_counts = self.synergy_engine._count_races(current_team)
            if card.race in race_counts:
                reasons.append(f"✓ Strengthens {card.race.value} synergy ({race_counts[card.race]}→{race_counts[card.race]+1})")

        # Power reasons
        if breakdown['power'] >= 80:
            reasons.append(f"💪 Strong card (ATK: {card.attack}, HP: {card.health})")

        # Efficiency reasons
        if breakdown['efficiency'] >= 70:
            total_stats = card.attack + card.health
            reasons.append(f"💰 Great value ({total_stats} stats for {card.cost}g)")

        # Tier reasons
        if card.tier_rank in ['S', 'A']:
            reasons.append(f"⭐ {card.tier_rank}-tier meta card")

        # Ability reasons
        if card.ability and len(card.ability) > 10:
            reasons.append(f"🎯 Special: {card.ability[:50]}")

        return reasons if reasons else ["Solid choice"]

    def analyze_shop(
        self,
        shop_cards: List[str],
        current_team: List[str],
        available_gold: int,
    ) -> Dict:
        """
        Complete shop analysis with recommendations

        Args:
            shop_cards: Cards in shop
            current_team: Current team
            available_gold: Available gold

        Returns:
            Dict with analysis results
        """
        recommendations = self.recommend_purchases(shop_cards, current_team, available_gold)

        # Get synergy status
        current_synergies = self.synergy_engine.calculate_team_synergies(current_team)
        synergy_recommendations = self.synergy_engine.get_synergy_recommendations(current_team)

        # Get team power
        team_power = self.synergy_engine.calculate_team_power(current_team)

        # Format recommendations with reasons
        formatted_recs = []
        for card_name, score, breakdown in recommendations[:5]:  # Top 5
            card = get_card_by_name(card_name)
            if card:
                reasons = self.get_recommendation_reasons(card, current_team, breakdown)
                formatted_recs.append({
                    'card': card,
                    'score': score,
                    'breakdown': breakdown,
                    'reasons': reasons,
                })

        return {
            'recommendations': formatted_recs,
            'current_synergies': current_synergies,
            'synergy_targets': synergy_recommendations,
            'team_power': team_power,
            'team_size': len(current_team),
            'available_gold': available_gold,
        }


def format_recommendation_display(analysis: Dict) -> str:
    """Format analysis results for display"""
    lines = []

    # Header
    lines.append("=== ARCANE RUSH ADVISOR ===\n")

    # Team status
    lines.append(f"Team: {analysis['team_size']} units | Power: {analysis['team_power']:.1f} | Gold: {analysis['available_gold']}g\n")

    # Current synergies
    lines.append("ACTIVE SYNERGIES:")
    if analysis['current_synergies']:
        from decision.synergy_engine import format_synergy_display
        lines.append(format_synergy_display(analysis['current_synergies']))
    else:
        lines.append("  None - start building synergies!")
    lines.append("")

    # Recommendations
    lines.append("SHOP RECOMMENDATIONS:")
    for i, rec in enumerate(analysis['recommendations'], 1):
        card = rec['card']
        score = rec['score']
        reasons = rec['reasons']

        # Star rating
        stars = "⭐" * min(3, int(score / 30) + 1)

        lines.append(f"{i}. {stars} {card.name} ({card.cost}g) - Score: {score:.1f}")
        lines.append(f"   {card.race.value} | ATK: {card.attack} HP: {card.health} | {card.tier_rank}-tier")

        for reason in reasons:
            lines.append(f"   {reason}")

        lines.append("")

    # Synergy targets
    if analysis['synergy_targets']:
        lines.append("SYNERGY TARGETS:")
        for race, priority, reason in analysis['synergy_targets'][:3]:
            lines.append(f"  • {race.value}: {reason}")

    return "\n".join(lines)


if __name__ == "__main__":
    # Test the recommendation engine
    engine = RecommendationEngine()

    # Test data
    current_team = ["orc_warrior", "orc_shaman", "elf_archer"]
    shop_cards = ["orc_berserker", "dwarf_guard", "elf_druid", "fireball", "knight"]
    available_gold = 10

    print("=== Recommendation Engine Test ===\n")
    print(f"Current team: {', '.join(current_team)}")
    print(f"Shop: {', '.join(shop_cards)}")
    print(f"Gold: {available_gold}g\n")

    # Get analysis
    analysis = engine.analyze_shop(shop_cards, current_team, available_gold)

    # Display
    print(format_recommendation_display(analysis))
