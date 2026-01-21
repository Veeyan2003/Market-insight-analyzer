import re
from schema import MarketingInsight

class BaselineAnalyzer:
    def __init__(self):
        # Define keywords for each category
        self.rules = {
            "Pricing": ["cost", "price", "expensive", "subscription", "billing", "money", "cheap"],
            "UI/UX": ["design", "color", "button", "layout", "look", "interface", "navigation"],
            "Performance": ["slow", "fast", "crash", "lag", "speed", "load", "bug", "broken"],
            "Support": ["help", "service", "support", "agent", "ticket", "email", "chat"]
        }

    def analyze(self, text: str) -> MarketingInsight:
        text = text.lower()
        
        # 1. Determine Category based on keyword counts
        scores = {cat: sum(1 for word in words if word in text) for cat, words in self.rules.items()}
        category = max(scores, key=scores.get) if any(scores.values()) else "Support"

        # 2. Simple Sentiment Heuristic
        pos_words = ["love", "great", "good", "happy", "improvement", "fast"]
        neg_words = ["hate", "bad", "expensive", "crash", "broken", "infuriating"]
        
        pos_score = sum(1 for w in pos_words if w in text)
        neg_score = sum(1 for w in neg_words if w in text)
        
        sentiment = "Neutral"
        if pos_score > neg_score: sentiment = "Positive"
        elif neg_score > pos_score: sentiment = "Negative"

        # 3. Output as Structured Data
        return MarketingInsight(
            sentiment=sentiment,
            category=category,
            key_themes=[w for words in self.rules.values() for w in words if w in text],
            action_item="Manual review required (Baseline Suggestion)",
            is_urgent=(sentiment == "Negative" and category == "Performance")
        )

# Quick Test
if __name__ == "__main__":
    analyzer = BaselineAnalyzer()
    print(analyzer.analyze("The app is crashing and the price is too high!"))