"""
Arcane Rush Decision & Odds Addon
Main entry point - ties together detection, decision, and overlay systems
"""

import sys
import time
from pathlib import Path
from typing import List, Optional
import numpy as np

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer

# Screen capture
try:
    import mss
    MSS_AVAILABLE = True
except ImportError:
    MSS_AVAILABLE = False
    print("Warning: mss not installed, screen capture disabled")

# Add to path
addon_dir = Path(__file__).parent
sys.path.append(str(addon_dir))

# Import our modules
from overlay.window import OverlayWindow
from decision.recommender import RecommendationEngine
from decision.probability import WinProbabilityCalculator
from detection.image_rec import find_image


class ArcaneRushAddon:
    """Main addon controller"""

    def __init__(self):
        # Initialize components
        self.recommendation_engine = RecommendationEngine()
        self.probability_calculator = WinProbabilityCalculator()

        # Screen capture
        if MSS_AVAILABLE:
            self.sct = mss.mss()
        else:
            self.sct = None

        # Game state
        self.current_team: List[str] = []
        self.shop_cards: List[str] = []
        self.available_gold: int = 0
        self.round_number: int = 1
        self.opponents_remaining: int = 16

        # UI
        self.app = None
        self.overlay = None

        # Settings
        self.update_interval_ms = 2000  # Update every 2 seconds
        self.detection_enabled = True

    def initialize_ui(self):
        """Initialize PyQt5 UI"""
        self.app = QApplication(sys.argv)
        self.overlay = OverlayWindow()

        # Connect refresh button to our update method
        self.overlay.refresh_button.clicked.connect(self.manual_update)

        # Set up automatic updates
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.automatic_update)
        self.update_timer.start(self.update_interval_ms)

        self.overlay.show()

    def capture_screenshot(self) -> Optional[np.ndarray]:
        """Capture game window screenshot"""
        if not self.sct:
            return None

        try:
            # Capture primary monitor
            # TODO: Add game window detection to capture specific window
            monitor = self.sct.monitors[1]
            screenshot = self.sct.grab(monitor)

            # Convert to numpy array (RGB)
            img = np.array(screenshot)
            img = img[:, :, :3]  # Remove alpha channel
            img = img[:, :, ::-1]  # BGR to RGB

            return img

        except Exception as e:
            print(f"Screenshot capture error: {e}")
            return None

    def detect_game_state(self, screenshot: np.ndarray) -> dict:
        """
        Detect current game state from screenshot

        Returns dict with detected information:
        - team: List of card names
        - shop_cards: List of card names in shop
        - gold: Available gold
        - round_number: Current round
        - phase: "recruitment" or "battle"
        """
        # TODO: Implement actual detection using OpenCV
        # This is a placeholder that returns mock data

        detected = {
            'team': self.current_team,  # Use existing for now
            'shop_cards': self.shop_cards,
            'gold': self.available_gold,
            'round_number': self.round_number,
            'phase': 'recruitment',
        }

        # In a real implementation:
        # 1. Detect game phase (recruitment vs battle)
        # 2. If in recruitment phase:
        #    - OCR gold amount
        #    - Detect shop card images using color histograms
        #    - Detect team composition from board
        # 3. Update round number from UI element

        return detected

    def analyze_game_state(self) -> dict:
        """
        Analyze current game state and generate recommendations

        Returns complete analysis dict for overlay
        """
        # Get shop recommendations
        shop_analysis = self.recommendation_engine.analyze_shop(
            self.shop_cards,
            self.current_team,
            self.available_gold,
        )

        # Calculate win probability
        probability = self.probability_calculator.calculate_win_probability(
            self.current_team,
            self.round_number,
            self.opponents_remaining,
        )

        # Combine into complete analysis
        analysis = {
            **shop_analysis,
            'probability': probability,
        }

        return analysis

    def manual_update(self):
        """Manually triggered update (from refresh button)"""
        print("Manual update triggered...")
        self.update()

    def automatic_update(self):
        """Automatically triggered update (from timer)"""
        if self.detection_enabled:
            self.update()

    def update(self):
        """Main update loop - capture, detect, analyze, display"""
        try:
            # 1. Capture screenshot
            screenshot = self.capture_screenshot()

            # 2. Detect game state
            if screenshot is not None and self.detection_enabled:
                detected = self.detect_game_state(screenshot)

                # Update state
                self.current_team = detected['team']
                self.shop_cards = detected['shop_cards']
                self.available_gold = detected['gold']
                self.round_number = detected['round_number']

            # 3. Analyze
            if self.current_team or self.shop_cards:
                analysis = self.analyze_game_state()

                # 4. Update display
                if self.overlay:
                    self.overlay.update_display(analysis)
            else:
                # No data yet
                if self.overlay:
                    self.overlay.set_loading_state()

        except Exception as e:
            print(f"Update error: {e}")
            import traceback
            traceback.print_exc()

    def load_test_data(self):
        """Load test data for development/testing"""
        print("Loading test data...")

        # Test team composition
        self.current_team = [
            "orc_warrior",
            "orc_shaman",
            "elf_archer",
            "dwarf_guard",
            "knight",
        ]

        # Test shop
        self.shop_cards = [
            "orc_berserker",
            "elf_druid",
            "dwarf_engineer",
            "fireball",
            "paladin",
            "goblin_bomber",
        ]

        # Test resources
        self.available_gold = 10
        self.round_number = 7
        self.opponents_remaining = 8

        print(f"Test data loaded:")
        print(f"  Team: {', '.join(self.current_team)}")
        print(f"  Shop: {', '.join(self.shop_cards)}")
        print(f"  Gold: {self.available_gold}g")
        print(f"  Round: {self.round_number}")

    def run(self):
        """Run the addon"""
        print("="*50)
        print("Arcane Rush Decision & Odds Addon")
        print("="*50)
        print()

        # Check dependencies
        if not MSS_AVAILABLE:
            print("WARNING: Screen capture not available (mss not installed)")
            print("Running in manual mode...")
            print()

        # Load test data for demonstration
        self.load_test_data()

        # Initialize UI
        print("Initializing overlay...")
        self.initialize_ui()

        # Initial update
        self.update()

        print()
        print("Addon running!")
        print()
        print("Controls:")
        print("  H - Hide/Show overlay")
        print("  R - Refresh data")
        print("  Q or ESC - Quit")
        print()
        print("The overlay will update automatically every 2 seconds")
        print()

        # Run Qt event loop
        sys.exit(self.app.exec_())


def main():
    """Main entry point"""
    addon = ArcaneRushAddon()

    # Check if running with test flag
    if "--test" in sys.argv:
        print("Running in TEST mode (using mock data)")
        addon.detection_enabled = False
        addon.load_test_data()

    addon.run()


if __name__ == "__main__":
    main()
