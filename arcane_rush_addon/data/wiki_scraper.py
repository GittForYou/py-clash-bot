"""
Arcane Rush Wiki Scraper
Fetches all card data from the official wiki
Run this locally to bypass 403 errors
"""

import requests
from bs4 import BeautifulSoup
import json
import time
from typing import List, Dict, Optional
import re


class ArcaneRushScraper:
    """Scrapes card data from Arcane Rush wiki"""

    BASE_URL = "https://wiki.arcanerush.geargames.com"

    # List of all dealers/heroes to scrape
    DEALERS = [
        "mortimer",
        # Add more dealer names here as you discover them
    ]

    def __init__(self, output_file: str = "cards_scraped.json"):
        self.output_file = output_file
        self.all_cards = {}
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def scrape_dealer_cards(self, dealer_name: str) -> Dict:
        """Scrape all cards for a specific dealer"""
        url = f"{self.BASE_URL}/dealer/{dealer_name}?category=Cards"
        print(f"Scraping {dealer_name} from {url}...")

        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')
            cards = self.parse_cards_from_page(soup, dealer_name)

            print(f"  Found {len(cards)} cards for {dealer_name}")
            return cards

        except requests.RequestException as e:
            print(f"  Error scraping {dealer_name}: {e}")
            return {}

    def parse_cards_from_page(self, soup: BeautifulSoup, dealer: str) -> Dict:
        """Parse card data from HTML"""
        cards = {}

        # Try to find card containers - adjust selectors based on actual HTML
        # These are common patterns, may need adjustment
        card_elements = soup.find_all(['div', 'article', 'section'], class_=re.compile(r'card|unit|item'))

        if not card_elements:
            # Try alternative selectors
            card_elements = soup.find_all('div', {'data-card': True})

        if not card_elements:
            # Fallback: try to find any structured data
            print(f"  Warning: No cards found with standard selectors for {dealer}")
            print(f"  Page title: {soup.title.string if soup.title else 'No title'}")

            # Try to extract any visible card names/data from tables
            tables = soup.find_all('table')
            for table in tables:
                cards.update(self.parse_table(table, dealer))

        for elem in card_elements:
            card_data = self.extract_card_data(elem, dealer)
            if card_data and card_data.get('name'):
                cards[card_data['name']] = card_data

        return cards

    def parse_table(self, table, dealer: str) -> Dict:
        """Parse cards from a table structure"""
        cards = {}
        rows = table.find_all('tr')

        # Try to identify header row
        headers = []
        for row in rows:
            headers_candidate = row.find_all(['th', 'td'])
            if headers_candidate and any('name' in str(h).lower() for h in headers_candidate):
                headers = [h.get_text(strip=True).lower() for h in headers_candidate]
                continue

            if not headers:
                continue

            cells = row.find_all('td')
            if len(cells) < 2:
                continue

            card_data = {'dealer': dealer}
            for i, cell in enumerate(cells):
                if i < len(headers):
                    header = headers[i]
                    value = cell.get_text(strip=True)

                    # Parse numeric values
                    if any(stat in header for stat in ['attack', 'health', 'cost', 'damage', 'hp']):
                        try:
                            value = int(re.sub(r'[^\d]', '', value))
                        except:
                            pass

                    card_data[header] = value

            if 'name' in card_data:
                cards[card_data['name']] = card_data

        return cards

    def extract_card_data(self, element, dealer: str) -> Optional[Dict]:
        """Extract card data from HTML element"""
        card = {'dealer': dealer}

        # Try to find card name
        name_elem = element.find(['h1', 'h2', 'h3', 'h4', 'span', 'div'], class_=re.compile(r'name|title'))
        if name_elem:
            card['name'] = name_elem.get_text(strip=True)

        # Try to find stats
        stats_patterns = {
            'cost': r'cost|mana|gold',
            'attack': r'attack|atk|damage|dmg',
            'health': r'health|hp|life',
            'rarity': r'rarity|tier',
            'race': r'race|faction|tribe|type',
            'ability': r'ability|effect|skill',
        }

        for stat_name, pattern in stats_patterns.items():
            stat_elem = element.find(text=re.compile(pattern, re.I))
            if stat_elem:
                # Try to get the value (might be in next sibling, parent, etc.)
                value = self.extract_stat_value(stat_elem)
                if value:
                    card[stat_name] = value

        # Try to extract from data attributes
        for attr in element.attrs:
            if attr.startswith('data-'):
                card[attr.replace('data-', '')] = element[attr]

        return card if len(card) > 1 else None

    def extract_stat_value(self, element) -> Optional[str]:
        """Extract stat value from element or its neighbors"""
        # Try current element
        text = element.string if hasattr(element, 'string') else str(element)
        numbers = re.findall(r'\d+', text)
        if numbers:
            return numbers[0]

        # Try next sibling
        if hasattr(element, 'next_sibling') and element.next_sibling:
            text = str(element.next_sibling)
            numbers = re.findall(r'\d+', text)
            if numbers:
                return numbers[0]

        # Try parent
        if hasattr(element, 'parent') and element.parent:
            text = element.parent.get_text(strip=True)
            numbers = re.findall(r'\d+', text)
            if numbers:
                return numbers[0]

        return None

    def scrape_all_dealers(self):
        """Scrape cards from all dealers"""
        print("Starting Arcane Rush wiki scrape...")
        print(f"Dealers to scrape: {', '.join(self.DEALERS)}")
        print()

        for dealer in self.DEALERS:
            cards = self.scrape_dealer_cards(dealer)
            self.all_cards.update(cards)
            time.sleep(1)  # Be nice to the server

        print(f"\nTotal cards scraped: {len(self.all_cards)}")

    def save_to_json(self):
        """Save scraped data to JSON file"""
        with open(self.output_file, 'w', encoding='utf-8') as f:
            json.dump(self.all_cards, f, indent=2, ensure_ascii=False)
        print(f"Saved card data to {self.output_file}")

    def scrape_and_save(self):
        """Main method: scrape all cards and save"""
        self.scrape_all_dealers()
        self.save_to_json()
        return self.all_cards


def discover_dealers(base_url: str = "https://wiki.arcanerush.geargames.com") -> List[str]:
    """
    Try to discover all dealer names from the wiki
    Run this first to find all dealers, then add them to DEALERS list
    """
    print("Attempting to discover dealers...")

    # Common dealer/hero discovery URLs
    discovery_urls = [
        f"{base_url}/heroes",
        f"{base_url}/dealers",
        f"{base_url}/cards",
        f"{base_url}",
    ]

    dealers = []
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    })

    for url in discovery_urls:
        try:
            print(f"  Checking {url}...")
            response = session.get(url, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Look for dealer/hero links
            links = soup.find_all('a', href=re.compile(r'/dealer/|/hero/'))
            for link in links:
                dealer_match = re.search(r'/(?:dealer|hero)/(\w+)', link['href'])
                if dealer_match:
                    dealer_name = dealer_match.group(1)
                    if dealer_name not in dealers:
                        dealers.append(dealer_name)
                        print(f"    Found: {dealer_name}")

            time.sleep(1)

        except requests.RequestException as e:
            print(f"  Error: {e}")

    return dealers


if __name__ == "__main__":
    import sys

    # Usage modes
    if len(sys.argv) > 1 and sys.argv[1] == "discover":
        print("=== Dealer Discovery Mode ===\n")
        dealers = discover_dealers()
        print(f"\nDiscovered {len(dealers)} dealers: {', '.join(dealers)}")
        print("\nAdd these to the DEALERS list in the script and run again to scrape cards.")

    else:
        print("=== Card Scraping Mode ===\n")
        scraper = ArcaneRushScraper(output_file="arcane_rush_cards.json")

        # First try to discover dealers
        print("Step 1: Discovering dealers...")
        discovered = discover_dealers()
        if discovered:
            scraper.DEALERS = discovered
            print(f"Using discovered dealers: {', '.join(discovered)}\n")

        print("Step 2: Scraping cards...")
        scraper.scrape_and_save()

        print("\n=== Complete! ===")
        print(f"Card data saved to: {scraper.output_file}")
        print("\nNext steps:")
        print("1. Review the JSON file to verify data quality")
        print("2. Add any missing dealers to DEALERS list and re-run")
        print("3. Run the card database importer to load into the addon")
