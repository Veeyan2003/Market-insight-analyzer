from openai import AzureOpenAI
from schema import MarketingInsight
from config import settings

class AIAnalyzer:
    def __init__(self):
        self.client = AzureOpenAI(
            api_key=settings.azure_openai_api_key,
            api_version="2024-08-01-preview",
            azure_endpoint=settings.azure_openai_endpoint
        )

    def analyze(self, text: str) -> MarketingInsight:
        # The System Prompt is where your "Mastery" shows. 
        # We tell the AI exactly how to behave.
        system_msg = (
            "You are a Senior Marketing Analyst. Analyze customer feedback. "
            "Identify the sentiment, the primary category, and key themes. "
            "Provide one specific, actionable item for the team."
        )

        # Using .parse() ensures the output matches your Pydantic model
        completion = self.client.beta.chat.completions.parse(
            model=settings.azure_openai_deployment_name,
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": text},
            ],
            response_format=MarketingInsight,
            temperature=1  # Zero temperature for consistency in comparison
        )

        return completion.choices[0].message.parsed

if __name__ == "__main__":
    # Test it with sarcasm that the baseline would fail
    test_text = "Oh great, the app crashed again. Just what I needed today."
    ai = AIAnalyzer()
    result = ai.analyze(test_text)
    print(f"AI Result: {result.sentiment} | Category: {result.category}")