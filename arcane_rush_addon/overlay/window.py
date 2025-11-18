"""
Arcane Rush Overlay Window
Transparent overlay that displays recommendations over the game
"""

from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QPushButton, QFrame
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QPalette, QColor
import sys
from typing import Dict, Optional


class OverlayWindow(QWidget):
    """Transparent overlay window for displaying recommendations"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Arcane Rush Advisor")

        # Window setup
        self.setup_window()
        self.setup_ui()

        # Update timer
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.on_update_tick)

        # State
        self.is_visible = True
        self.analysis_data = None

    def setup_window(self):
        """Configure window properties"""
        # Make window frameless and always on top
        self.setWindowFlags(
            Qt.WindowStaysOnTopHint |
            Qt.FramelessWindowHint |
            Qt.Tool
        )

        # Semi-transparent background
        self.setAttribute(Qt.WA_TranslucentBackground)

        # Set size and position
        self.setGeometry(20, 100, 400, 600)

    def setup_ui(self):
        """Create UI elements"""
        # Main layout
        layout = QVBoxLayout()
        layout.setSpacing(5)
        layout.setContentsMargins(10, 10, 10, 10)

        # Container frame for background
        self.container = QFrame()
        self.container.setStyleSheet("""
            QFrame {
                background-color: rgba(20, 20, 30, 220);
                border: 2px solid rgba(100, 150, 255, 180);
                border-radius: 10px;
            }
        """)

        container_layout = QVBoxLayout()
        self.container.setLayout(container_layout)

        # Header
        self.header_label = QLabel("⚔ ARCANE RUSH ADVISOR ⚔")
        self.header_label.setStyleSheet("""
            QLabel {
                color: #FFD700;
                font-size: 18px;
                font-weight: bold;
                padding: 5px;
            }
        """)
        self.header_label.setAlignment(Qt.AlignCenter)
        container_layout.addWidget(self.header_label)

        # Separator
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setStyleSheet("background-color: rgba(100, 150, 255, 100);")
        container_layout.addWidget(separator)

        # Team status section
        self.team_status_label = QLabel("Team: Loading...")
        self.team_status_label.setStyleSheet("color: #FFFFFF; font-size: 12px; padding: 5px;")
        container_layout.addWidget(self.team_status_label)

        # Synergies section
        self.synergies_label = QLabel("SYNERGIES\n---")
        self.synergies_label.setStyleSheet("""
            QLabel {
                color: #87CEEB;
                font-size: 11px;
                padding: 5px;
                font-family: monospace;
            }
        """)
        self.synergies_label.setWordWrap(True)
        container_layout.addWidget(self.synergies_label)

        # Separator
        separator2 = QFrame()
        separator2.setFrameShape(QFrame.HLine)
        separator2.setStyleSheet("background-color: rgba(100, 150, 255, 100);")
        container_layout.addWidget(separator2)

        # Recommendations section
        self.recommendations_label = QLabel("SHOP RECOMMENDATIONS\n---")
        self.recommendations_label.setStyleSheet("""
            QLabel {
                color: #90EE90;
                font-size: 11px;
                padding: 5px;
                font-family: monospace;
            }
        """)
        self.recommendations_label.setWordWrap(True)
        container_layout.addWidget(self.recommendations_label)

        # Separator
        separator3 = QFrame()
        separator3.setFrameShape(QFrame.HLine)
        separator3.setStyleSheet("background-color: rgba(100, 150, 255, 100);")
        container_layout.addWidget(separator3)

        # Win probability section
        self.probability_label = QLabel("WIN CHANCE\n---")
        self.probability_label.setStyleSheet("""
            QLabel {
                color: #FFA500;
                font-size: 13px;
                font-weight: bold;
                padding: 5px;
            }
        """)
        self.probability_label.setAlignment(Qt.AlignCenter)
        container_layout.addWidget(self.probability_label)

        # Control buttons
        button_layout = QVBoxLayout()

        self.toggle_button = QPushButton("Hide [H]")
        self.toggle_button.setStyleSheet("""
            QPushButton {
                background-color: rgba(70, 70, 90, 200);
                color: white;
                border: 1px solid rgba(100, 150, 255, 150);
                border-radius: 5px;
                padding: 5px;
                font-size: 10px;
            }
            QPushButton:hover {
                background-color: rgba(90, 90, 110, 220);
            }
        """)
        self.toggle_button.clicked.connect(self.toggle_visibility)
        button_layout.addWidget(self.toggle_button)

        self.refresh_button = QPushButton("Refresh [R]")
        self.refresh_button.setStyleSheet("""
            QPushButton {
                background-color: rgba(70, 90, 70, 200);
                color: white;
                border: 1px solid rgba(100, 255, 100, 150);
                border-radius: 5px;
                padding: 5px;
                font-size: 10px;
            }
            QPushButton:hover {
                background-color: rgba(90, 110, 90, 220);
            }
        """)
        self.refresh_button.clicked.connect(self.force_refresh)
        button_layout.addWidget(self.refresh_button)

        container_layout.addLayout(button_layout)

        # Add container to main layout
        layout.addWidget(self.container)

        self.setLayout(layout)

    def update_display(self, analysis: Optional[Dict]):
        """Update display with new analysis data"""
        if not analysis:
            self.set_loading_state()
            return

        self.analysis_data = analysis

        # Update team status
        team_size = analysis.get('team_size', 0)
        team_power = analysis.get('team_power', 0)
        gold = analysis.get('available_gold', 0)
        self.team_status_label.setText(
            f"Team: {team_size} units | Power: {team_power:.1f} | Gold: {gold}g"
        )

        # Update synergies
        synergies = analysis.get('current_synergies', {})
        if synergies:
            synergy_text = "SYNERGIES\n"
            from decision.synergy_engine import format_synergy_display
            synergy_text += format_synergy_display(synergies)
        else:
            synergy_text = "SYNERGIES\nNo active synergies yet"
        self.synergies_label.setText(synergy_text)

        # Update recommendations
        recommendations = analysis.get('recommendations', [])
        if recommendations:
            rec_text = "SHOP RECOMMENDATIONS\n"
            for i, rec in enumerate(recommendations[:3], 1):
                card = rec['card']
                score = rec['score']
                stars = "⭐" * min(3, int(score / 30) + 1)

                rec_text += f"\n{i}. {stars} {card.name} ({card.cost}g)\n"
                rec_text += f"   {card.race.value} | {card.attack}/{card.health} | {card.tier_rank}-tier\n"

                # Add top reason
                if rec['reasons']:
                    rec_text += f"   {rec['reasons'][0]}\n"
        else:
            rec_text = "SHOP RECOMMENDATIONS\nNo recommendations available"
        self.recommendations_label.setText(rec_text)

        # Update win probability
        prob_data = analysis.get('probability', {})
        if prob_data:
            prob = prob_data.get('win_probability', 50)
            rating, description = self.get_probability_rating(prob)

            prob_text = f"{rating}\n{prob:.1f}%\n{description}"
        else:
            prob_text = "WIN CHANCE\nCalculating..."
        self.probability_label.setText(prob_text)

    def get_probability_rating(self, probability: float) -> tuple:
        """Get rating for probability"""
        if probability >= 80:
            return ("🔥 DOMINANT", "Very high chance")
        elif probability >= 65:
            return ("✓ STRONG", "Good position")
        elif probability >= 50:
            return ("~ EVEN", "50/50 matchup")
        elif probability >= 35:
            return ("⚠ WEAK", "Need upgrades")
        else:
            return ("💀 CRITICAL", "Very low chance")

    def set_loading_state(self):
        """Show loading state"""
        self.team_status_label.setText("Team: Loading...")
        self.synergies_label.setText("SYNERGIES\nDetecting...")
        self.recommendations_label.setText("SHOP RECOMMENDATIONS\nAnalyzing...")
        self.probability_label.setText("WIN CHANCE\nCalculating...")

    def toggle_visibility(self):
        """Toggle overlay visibility"""
        self.is_visible = not self.is_visible
        if self.is_visible:
            self.container.show()
            self.toggle_button.setText("Hide [H]")
        else:
            self.container.hide()
            self.toggle_button.setText("Show [H]")

    def force_refresh(self):
        """Force refresh of data"""
        # This will be connected to the main loop's refresh method
        self.set_loading_state()

    def on_update_tick(self):
        """Called periodically to update display"""
        # This can be used for animations or periodic updates
        pass

    def keyPressEvent(self, event):
        """Handle keyboard shortcuts"""
        if event.key() == Qt.Key_H:
            self.toggle_visibility()
        elif event.key() == Qt.Key_R:
            self.force_refresh()
        elif event.key() == Qt.Key_Q or event.key() == Qt.Key_Escape:
            self.close()

    def start_update_timer(self, interval_ms: int = 1000):
        """Start the update timer"""
        self.update_timer.start(interval_ms)

    def stop_update_timer(self):
        """Stop the update timer"""
        self.update_timer.stop()


def test_overlay():
    """Test the overlay window"""
    app = QApplication(sys.argv)

    # Create overlay
    overlay = OverlayWindow()
    overlay.show()

    # Test data
    test_analysis = {
        'team_size': 5,
        'team_power': 234.5,
        'available_gold': 8,
        'current_synergies': {},  # Would be populated
        'recommendations': [
            {
                'card': type('Card', (), {
                    'name': 'Orc Berserker',
                    'cost': 5,
                    'race': type('Race', (), {'value': 'Orc'})(),
                    'attack': 120,
                    'health': 80,
                    'tier_rank': 'A'
                })(),
                'score': 85,
                'reasons': ['🔥 Unlocks Orc synergy tier 2'],
            }
        ],
        'probability': {
            'win_probability': 67.5
        }
    }

    # Update display after 1 second
    QTimer.singleShot(1000, lambda: overlay.update_display(test_analysis))

    sys.exit(app.exec_())


if __name__ == "__main__":
    test_overlay()
