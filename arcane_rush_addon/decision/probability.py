"""
Arcane Rush Win Probability Calculator
Estimates chances of winning based on team composition and power
"""

from typing import List, Dict, Tuple
import math
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from data.card_database import Card, get_card_by_name
from decision.synergy_engine import SynergyEngine


class WinProbabilityCalculator:
    """Calculates win probability based on team metrics"""

    def __init__(self):
        self.synergy_engine = SynergyEngine()

        # Baseline metrics (tuned based on game meta)
        self.AVERAGE_TEAM_POWER = 200.0  # Typical mid-game team power
        self.AVERAGE_SYNERGY_COUNT = 1.5  # Average active synergies
        self.AVERAGE_TEAM_SIZE = 7  # Average team size
        self.AVERAGE_TIER_RATING = 2.5  # Average tier (3=B, 4=A, 5=S)

    def calculate_win_probability(
        self,
        team: List[str],
        round_number: int = 5,
        opponents_remaining: int = 8,
    ) -> Dict[str, float]:
        """
        Calculate win probability and component scores

        Args:
            team: Current team composition
            round_number: Current round (1-16+)
            opponents_remaining: Number of opponents left

        Returns:
            Dict with probability and breakdown scores
        """
        # Calculate component scores
        power_score = self._calculate_power_score(team)
        synergy_score = self._calculate_synergy_score(team)
        team_size_score = self._calculate_team_size_score(team, round_number)
        tier_score = self._calculate_tier_score(team)

        # Weight factors (adjust based on game phase)
        weights = self._get_phase_weights(round_number, opponents_remaining)

        # Calculate weighted score
        total_score = (
            power_score * weights['power'] +
            synergy_score * weights['synergy'] +
            team_size_score * weights['team_size'] +
            tier_score * weights['tier']
        )

        # Adjust for game phase
        phase_multiplier = self._get_phase_multiplier(round_number, opponents_remaining)
        adjusted_score = total_score * phase_multiplier

        # Convert to probability (0-100%)
        # Use sigmoid function for smooth curve
        probability = self._score_to_probability(adjusted_score)

        return {
            'win_probability': probability,
            'power_score': power_score,
            'synergy_score': synergy_score,
            'team_size_score': team_size_score,
            'tier_score': tier_score,
            'total_score': total_score,
            'phase': self._get_game_phase(round_number, opponents_remaining),
        }

    def _calculate_power_score(self, team: List[str]) -> float:
        """Calculate power score relative to average (0-100)"""
        team_power = self.synergy_engine.calculate_team_power(team)
        ratio = team_power / self.AVERAGE_TEAM_POWER

        # Convert to 0-100 scale
        score = 50 + (ratio - 1.0) * 25
        return max(0.0, min(100.0, score))

    def _calculate_synergy_score(self, team: List[str]) -> float:
        """Calculate synergy score (0-100)"""
        synergies = self.synergy_engine.calculate_team_synergies(team)
        synergy_count = len(synergies)

        # Base score from number of synergies
        score = (synergy_count / self.AVERAGE_SYNERGY_COUNT) * 50

        # Bonus for high-tier synergies
        for race, (count, description, bonuses) in synergies.items():
            if count >= 6:
                score += 25  # Max tier bonus
            elif count >= 4:
                score += 15  # Mid tier bonus

        return max(0.0, min(100.0, score))

    def _calculate_team_size_score(self, team: List[str], round_number: int) -> float:
        """Calculate team size score relative to expected (0-100)"""
        team_size = len(team)

        # Expected team size increases with round
        expected_size = min(2 + round_number * 0.8, 10)

        ratio = team_size / expected_size
        score = ratio * 50

        return max(0.0, min(100.0, score))

    def _calculate_tier_score(self, team: List[str]) -> float:
        """Calculate average tier quality score (0-100)"""
        tier_values = {'S': 5, 'A': 4, 'B': 3, 'C': 2, 'D': 1}

        if not team:
            return 50.0

        total_tier_value = 0
        for card_name in team:
            card = get_card_by_name(card_name)
            if card:
                total_tier_value += tier_values.get(card.tier_rank, 3)

        avg_tier = total_tier_value / len(team)
        ratio = avg_tier / self.AVERAGE_TIER_RATING

        score = ratio * 50
        return max(0.0, min(100.0, score))

    def _get_phase_weights(self, round_number: int, opponents_remaining: int) -> Dict[str, float]:
        """Get weight factors based on game phase"""
        phase = self._get_game_phase(round_number, opponents_remaining)

        if phase == "early":
            # Early game: team size and tier matter most
            return {
                'power': 0.20,
                'synergy': 0.25,
                'team_size': 0.35,
                'tier': 0.20,
            }
        elif phase == "mid":
            # Mid game: synergies start mattering
            return {
                'power': 0.30,
                'synergy': 0.35,
                'team_size': 0.20,
                'tier': 0.15,
            }
        else:  # late
            # Late game: power and synergies dominate
            return {
                'power': 0.40,
                'synergy': 0.40,
                'team_size': 0.10,
                'tier': 0.10,
            }

    def _get_game_phase(self, round_number: int, opponents_remaining: int) -> str:
        """Determine game phase"""
        if round_number <= 5 or opponents_remaining >= 12:
            return "early"
        elif round_number <= 10 or opponents_remaining >= 6:
            return "mid"
        else:
            return "late"

    def _get_phase_multiplier(self, round_number: int, opponents_remaining: int) -> float:
        """Get multiplier based on game phase"""
        phase = self._get_game_phase(round_number, opponents_remaining)

        # In late game, differences matter more
        if phase == "late":
            return 1.2
        elif phase == "mid":
            return 1.0
        else:  # early
            return 0.9

    def _score_to_probability(self, score: float) -> float:
        """
        Convert score to win probability using sigmoid function

        Args:
            score: Combined score (typically 0-100)

        Returns:
            Probability percentage (0-100)
        """
        # Sigmoid function: P = 1 / (1 + e^(-k * (x - x0)))
        # Where x0 is the midpoint (50) and k controls steepness
        k = 0.08  # Steepness factor
        x0 = 50.0  # Midpoint

        try:
            probability = 100.0 / (1.0 + math.exp(-k * (score - x0)))
        except OverflowError:
            # Handle extreme values
            probability = 100.0 if score > x0 else 0.0

        return max(0.0, min(100.0, probability))

    def get_probability_text(self, probability: float) -> Tuple[str, str]:
        """
        Get descriptive text for probability

        Args:
            probability: Win probability (0-100)

        Returns:
            (rating, description) tuple
        """
        if probability >= 80:
            return ("🔥 DOMINANT", "Very high chance to win")
        elif probability >= 65:
            return ("✓ STRONG", "Good position to win")
        elif probability >= 50:
            return ("~ EVEN", "50/50 matchup")
        elif probability >= 35:
            return ("⚠ WEAK", "Struggling, need upgrades")
        else:
            return ("💀 CRITICAL", "Very low win chance")

    def suggest_improvements(
        self,
        team: List[str],
        analysis: Dict,
    ) -> List[str]:
        """
        Suggest what to focus on to improve win chance

        Args:
            team: Current team
            analysis: Result from calculate_win_probability

        Returns:
            List of suggestion strings
        """
        suggestions = []

        # Check component scores
        if analysis['team_size_score'] < 40:
            suggestions.append("🔴 Build team size - you need more units!")

        if analysis['synergy_score'] < 40:
            suggestions.append("🔴 Build synergies - focus on one race")

        if analysis['power_score'] < 40:
            suggestions.append("🔴 Upgrade power - buy stronger units")

        if analysis['tier_score'] < 40:
            suggestions.append("🔴 Improve quality - target S/A tier cards")

        # Give positive feedback too
        if analysis['synergy_score'] >= 70:
            suggestions.append("✓ Strong synergies - keep building them!")

        if analysis['power_score'] >= 70:
            suggestions.append("✓ High power team - maintain advantage!")

        return suggestions if suggestions else ["Keep building your composition!"]


def format_probability_display(analysis: Dict, suggestions: List[str]) -> str:
    """Format probability analysis for display"""
    prob = analysis['win_probability']
    rating, description = WinProbabilityCalculator().get_probability_text(prob)

    lines = []
    lines.append("=== WIN PROBABILITY ===\n")
    lines.append(f"{rating}")
    lines.append(f"{prob:.1f}% - {description}\n")

    # Component breakdown
    lines.append("Breakdown:")
    lines.append(f"  Power:    {'█' * int(analysis['power_score']/10)} {analysis['power_score']:.1f}")
    lines.append(f"  Synergy:  {'█' * int(analysis['synergy_score']/10)} {analysis['synergy_score']:.1f}")
    lines.append(f"  Size:     {'█' * int(analysis['team_size_score']/10)} {analysis['team_size_score']:.1f}")
    lines.append(f"  Quality:  {'█' * int(analysis['tier_score']/10)} {analysis['tier_score']:.1f}\n")

    # Suggestions
    lines.append("Focus:")
    for suggestion in suggestions:
        lines.append(f"  {suggestion}")

    return "\n".join(lines)


if __name__ == "__main__":
    # Test the probability calculator
    calculator = WinProbabilityCalculator()

    # Test teams
    weak_team = ["goblin", "skeleton"]
    decent_team = ["orc_warrior", "orc_shaman", "elf_archer", "dwarf_guard"]
    strong_team = ["orc_warrior", "orc_shaman", "orc_berserker", "paladin", "necromancer", "elf_ranger"]

    for team_name, team in [("Weak", weak_team), ("Decent", decent_team), ("Strong", strong_team)]:
        print(f"=== {team_name} Team ===")
        print(f"Team: {', '.join(team)}\n")

        analysis = calculator.calculate_win_probability(team, round_number=7, opponents_remaining=8)
        suggestions = calculator.suggest_improvements(team, analysis)

        print(format_probability_display(analysis, suggestions))
        print("\n" + "="*50 + "\n")
