from pydantic import BaseModel, Field
from typing import List

class MarketingInsight(BaseModel):
    sentiment: str = Field(description="Positive, Negative, or Neutral")
    category: str = Field(description="Pricing, UI/UX, Performance, or Support")
    key_themes: List[str] = Field(description="List of specific keywords/themes identified")
    action_item: str = Field(description="A single actionable suggestion for the marketing team")
    is_urgent: bool = Field(description="True if the feedback requires immediate attention")