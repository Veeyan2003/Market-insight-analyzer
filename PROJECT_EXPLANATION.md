# Complete Project Explanation: Marketing Insights Analyzer

## 🎯 **Project Purpose (The Big Picture)**
This project compares two different approaches to analyzing customer feedback:
1. **AI-Powered Analysis** (Azure OpenAI) - Uses machine learning to understand context and meaning
2. **Baseline Analysis** (Rule-based) - Uses simple keyword matching and hardcoded rules

The goal is to show that AI can extract richer insights from customer feedback compared to traditional keyword-based methods.

---

## 📁 **File-by-File Breakdown**

### **1. `schema.py` - Data Structure Definition**

**Purpose:** Defines the exact shape of data that both analyzers must return.

```python
from pydantic import BaseModel, Field
from typing import List
```

- **`pydantic`**: A library that validates data structures. Ensures data matches expected format.
- **`BaseModel`**: A class that defines a data structure with validation rules.
- **`Field`**: Allows adding descriptions and constraints to each field.

```python
class MarketingInsight(BaseModel):
    sentiment: str = Field(description="Positive, Negative, or Neutral")
    category: str = Field(description="Pricing, UI/UX, Performance, or Support")
    key_themes: List[str] = Field(description="List of specific keywords/themes identified")
    action_item: str = Field(description="A single actionable suggestion for the marketing team")
    is_urgent: bool = Field(description="True if the feedback requires immediate attention")
```

**What this means:**
- Every analysis result MUST have these 5 fields
- `sentiment`: Whether feedback is positive, negative, or neutral
- `category`: Which area of the product/service is mentioned (pricing, UI, etc.)
- `key_themes`: List of important words/topics found
- `action_item`: One specific thing the team should do
- `is_urgent`: Boolean flag for critical issues

**Why it's important:** Both AI and baseline analyzers return the same structure, so we can compare them fairly.

---

### **2. `config.py` - Configuration Management**

**Purpose:** Stores all settings in one place (API keys, endpoints, model names).

```python
import os
from pydantic_settings import BaseSettings, SettingsConfigDict
```

- **`os`**: Access environment variables
- **`pydantic_settings`**: Loads settings from environment variables or `.env` files

```python
class Settings(BaseSettings):
    azure_openai_api_key: str = "your_key"
    azure_openai_endpoint: str = "your_endpoint"
    azure_openai_deployment_name: str = "gpt-4o"
    azure_openai_api_version: str = "2024-08-01-preview"
    categories: list = ["Pricing", "UI/UX", "Performance", "Support"]
    
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
```

**What each setting does:**
- **`azure_openai_api_key`**: Secret key to authenticate with Azure OpenAI service
- **`azure_openai_endpoint`**: URL where Azure OpenAI service is hosted
- **`azure_openai_deployment_name`**: Which AI model to use (e.g., "gpt-4o")
- **`azure_openai_api_version`**: API version to use
- **`categories`**: List of valid categories for classification
- **`env_file=".env"`**: Looks for a `.env` file to load settings (keeps secrets out of code)

**Why it's important:** Centralizes configuration, makes it easy to change settings without modifying code.

---

### **3. `ai_analyzer.py` - AI-Powered Analysis Engine**

**Purpose:** Uses Azure OpenAI to analyze customer feedback with semantic understanding.

```python
from openai import AzureOpenAI
from schema import MarketingInsight
from config import settings
```

**Imports explained:**
- **`AzureOpenAI`**: Client library to communicate with Azure's OpenAI service
- **`MarketingInsight`**: The data structure we defined in `schema.py`
- **`settings`**: Configuration object from `config.py`

```python
class AIAnalyzer:
    def __init__(self):
        self.client = AzureOpenAI(
            api_key=settings.azure_openai_api_key,
            api_version="2024-08-01-preview",
            azure_endpoint=settings.azure_openai_endpoint
        )
```

**Constructor (`__init__`):**
- Creates a connection client to Azure OpenAI
- Uses settings from `config.py` for credentials
- This client will be used to send requests to the AI model

```python
def analyze(self, text: str) -> MarketingInsight:
```

**Method signature:**
- **`text: str`**: Input parameter - the customer feedback text to analyze
- **`-> MarketingInsight`**: Return type - will return a `MarketingInsight` object

```python
system_msg = (
    "You are a Senior Marketing Analyst. Analyze customer feedback. "
    "Identify the sentiment, the primary category, and key themes. "
    "Provide one specific, actionable item for the team."
)
```

**System prompt:**
- Tells the AI what role to play and what to do
- This is like giving instructions to an employee
- The AI will follow these instructions when analyzing text

```python
completion = self.client.beta.chat.completions.parse(
    model=settings.azure_openai_deployment_name,
    messages=[
        {"role": "system", "content": system_msg},
        {"role": "user", "content": text},
    ],
    response_format=MarketingInsight,
    temperature=1
)
```

**API call breakdown:**
- **`beta.chat.completions.parse`**: Special method that forces output to match a Pydantic model
- **`model`**: Which AI model to use (from config)
- **`messages`**: Conversation history
  - **`role: "system"`**: Instructions for the AI
  - **`role: "user"`**: The actual customer feedback
- **`response_format=MarketingInsight`**: Forces output to match our schema
- **`temperature=1`**: Randomness level (0=deterministic, 1=creative, note: comment says "Zero" but code uses 1)

```python
return completion.choices[0].message.parsed
```

**Return statement:**
- API returns multiple choices, we take the first one (`.choices[0]`)
- Access the message content (`.message`)
- Get the parsed Pydantic object (`.parsed`) - already validated and structured

**Why AI is powerful:** It understands context, sarcasm, and nuance that keyword matching can't.

---

### **4. `baseline.py` - Rule-Based Analysis Engine**

**Purpose:** Simple keyword-matching approach to classify feedback (no AI needed).

```python
import re
from schema import MarketingInsight
```

- **`re`**: Regular expressions library (though not actually used in this code)
- **`MarketingInsight`**: Same schema - both analyzers return the same structure

```python
class BaselineAnalyzer:
    def __init__(self):
        self.rules = {
            "Pricing": ["cost", "price", "expensive", "subscription", "billing", "money", "cheap"],
            "UI/UX": ["design", "color", "button", "layout", "look", "interface", "navigation"],
            "Performance": ["slow", "fast", "crash", "lag", "speed", "load", "bug", "broken"],
            "Support": ["help", "service", "support", "agent", "ticket", "email", "chat"]
        }
```

**Rules dictionary:**
- Maps each category to a list of keywords
- If text contains these words, it likely belongs to that category
- This is a **deterministic** approach - always gives same result for same input

```python
def analyze(self, text: str) -> MarketingInsight:
    text = text.lower()
```

**Method start:**
- Converts text to lowercase so matching is case-insensitive
- "COST" and "cost" will both match

```python
scores = {cat: sum(1 for word in words if word in text) for cat, words in self.rules.items()}
```

**Dictionary comprehension breakdown:**
- Iterates through each category and its keywords
- Counts how many keywords appear in the text
- Creates a dictionary: `{"Pricing": 2, "UI/UX": 0, ...}`

**Step by step:**
1. `self.rules.items()` → `("Pricing", ["cost", "price", ...]), ("UI/UX", [...]), ...`
2. For each category-word list pair: `for cat, words in ...`
3. Count matches: `sum(1 for word in words if word in text)`
4. Store count in dictionary with category as key

```python
category = max(scores, key=scores.get) if any(scores.values()) else "Support"
```

**Category selection:**
- **`max(scores, key=scores.get)`**: Finds category with highest keyword count
- **`if any(scores.values())`**: Checks if at least one keyword was found
- **`else "Support"`**: Default category if no keywords found

```python
pos_words = ["love", "great", "good", "happy", "improvement", "fast"]
neg_words = ["hate", "bad", "expensive", "crash", "broken", "infuriating"]

pos_score = sum(1 for w in pos_words if w in text)
neg_score = sum(1 for w in neg_words if w in text)

sentiment = "Neutral"
if pos_score > neg_score: sentiment = "Positive"
elif neg_score > pos_score: sentiment = "Negative"
```

**Sentiment analysis:**
- Count positive and negative keywords
- Compare counts to determine sentiment
- Default to "Neutral" if equal or no matches

**Limitation:** Can't handle sarcasm like "Oh great, the app crashed again"

```python
return MarketingInsight(
    sentiment=sentiment,
    category=category,
    key_themes=[w for words in self.rules.values() for w in words if w in text],
    action_item="Manual review required (Baseline Suggestion)",
    is_urgent=(sentiment == "Negative" and category == "Performance")
)
```

**Return object:**
- Creates `MarketingInsight` with all required fields
- **`key_themes`**: Nested list comprehension - flattens all rules and finds matching keywords
- **`action_item`**: Generic placeholder (baseline can't generate suggestions)
- **`is_urgent`**: True only if negative performance feedback

---

### **5. `comparator.py` - Standalone Comparison Tool**

**Purpose:** Command-line tool to compare both analyzers without the web interface.

```python
import time
import json
from baseline import BaselineAnalyzer
from ai_analyzer import AIAnalyzer
```

- **`time`**: For measuring how long analysis takes (latency)
- **`json`**: For reading the test data file

```python
class MetricsComparator:
    def __init__(self):
        self.baseline = BaselineAnalyzer()
        self.ai = AIAnalyzer()
        self.cost_per_1k_tokens = 0.00175
```

**Initialization:**
- Creates instances of both analyzers
- Sets cost per 1000 tokens (for calculating API costs)

```python
def run_comparison(self, data_path: str):
    with open(data_path, 'r') as f:
        samples = json.load(f)
```

**Method start:**
- Opens and reads JSON file containing test samples
- `with open()` ensures file is closed after reading

```python
results = []
for sample in samples:
    text = sample['text']
    truth = sample['ground_truth']
```

**Loop through test data:**
- Each sample has:
  - `text`: Customer feedback to analyze
  - `ground_truth`: Known correct answer for comparison

```python
start_b = time.perf_counter()
res_b = self.baseline.analyze(text)
lat_b = (time.perf_counter() - start_b) * 1000
```

**Measuring baseline performance:**
- **`time.perf_counter()`**: High-precision timer
- Measure time before and after analysis
- Convert to milliseconds: `* 1000`

```python
start_ai = time.perf_counter()
res_ai = self.ai.analyze(text)
lat_ai = (time.perf_counter() - start_ai) * 1000
```

**Measuring AI performance:**
- Same timing approach
- AI calls are slower (network request to Azure)

```python
results.append({
    "text": text[:30] + "...",
    "baseline_match": res_b.sentiment == truth['sentiment'],
    "ai_match": res_ai.sentiment == truth['ground_truth']['sentiment'],
    "latency_ms": {"baseline": lat_b, "ai": lat_ai},
    "cost_est": (len(text.split()) * 1.3 * self.cost_per_1k_tokens) / 1000
})
```

**Result collection:**
- **`text[:30] + "..."`**: Truncates text for display
- **`baseline_match`**: Boolean - did baseline get sentiment right?
- **`ai_match`**: Boolean - did AI get sentiment right?
- **`latency_ms`**: Speed comparison
- **`cost_est`**: Estimates API cost (word count * 1.3 tokens per word * cost)

```python
def print_report(self, results):
    b_acc = sum(1 for r in results if r['baseline_match']) / len(results)
    ai_acc = sum(1 for r in results if r['ai_match']) / len(results)
```

**Accuracy calculation:**
- Counts correct predictions
- Divides by total samples to get percentage
- **`sum(1 for r in results if condition)`**: Counts how many items match condition

---

### **6. `main.py` - Streamlit Web Application**

**Purpose:** User-friendly web interface to interact with both analyzers and see comparisons.

```python
import streamlit as st
import pandas as pd
import plotly.express as px
import time
import json
from ai_analyzer import AIAnalyzer
from baseline import BaselineAnalyzer
```

**Imports explained:**
- **`streamlit`**: Framework for building web apps in Python (creates UI)
- **`pandas`**: Data manipulation library (creates tables/dataframes)
- **`plotly.express`**: Creates interactive charts
- **`time`**: For measuring latency
- **`json`**: For reading test data

```python
st.set_page_config(page_title="Marketing Insights Analyzer", layout="wide")
st.title("🎯 Marketing Insights Analyzer: AI vs. Baseline")
```

**Streamlit basics:**
- **`st.set_page_config()`**: Sets page title and layout style
- **`st.title()`**: Displays a heading on the page
- Everything you write with `st.*` appears on the webpage

```python
ai_engine = AIAnalyzer()
baseline_engine = BaselineAnalyzer()
```

**Initialize analyzers:**
- Creates instances once when page loads
- Can be reused for multiple analyses

```python
tab1, tab2 = st.tabs(["🧪 Phase 1 & 2: Single Test", "📊 Phase 3: Comparative Analysis"])
```

**Tab creation:**
- Creates two tabs in the web interface
- **Tab 1**: Test single feedback
- **Tab 2**: Batch comparison

#### **Tab 1: Single Test**

**Note:** Tab 1 is for **interactive testing** and **visual comparison**. It doesn't require ground truth, but you can optionally provide it to see accuracy metrics.

```python
with tab1:
    user_input = st.text_area("Input Raw Customer Feedback:", 
                              placeholder="e.g., The UI is great but the monthly cost is too high...",
                              height=150)
```

**Text input:**
- **`st.text_area()`**: Creates a large text box for user input
- User types customer feedback here

```python
# Optional ground truth input for accuracy measurement
with st.expander("🔍 Optional: Provide Ground Truth (for accuracy measurement)"):
    st.markdown("*If you know the correct sentiment and category, provide them to see accuracy.*")
    col_gt1, col_gt2 = st.columns(2)
    with col_gt1:
        gt_sentiment = st.selectbox("Expected Sentiment:", ["", "Positive", "Negative", "Neutral"], index=0)
    with col_gt2:
        gt_category = st.selectbox("Expected Category:", ["", "Pricing", "UI/UX", "Performance", "Support"], index=0)
```

**Optional ground truth input:**
- **`st.expander()`**: Creates a collapsible section (click to expand/collapse)
- **`st.selectbox()`**: Dropdown menu for selecting options
- User can optionally provide the correct answer to see if predictions match
- **Important distinction:** Without ground truth, you can only do visual comparison, not measure accuracy

```python
if st.button("Generate Insights"):
```

**Button:**
- Creates a clickable button
- Code inside only runs when button is clicked

```python
col1, col2 = st.columns(2)
```

**Layout:**
- Creates two side-by-side columns
- Will show AI results on left, baseline on right

```python
start_ai = time.perf_counter()
res_ai = ai_engine.analyze(user_input)
lat_ai = (time.perf_counter() - start_ai) * 1000
```

**AI analysis with timing:**
- Records start time
- Analyzes feedback
- Calculates latency in milliseconds

```python
with col1:
    st.subheader("🤖 Phase 1: Azure OpenAI (Probabilistic)")
    st.success(f"**Sentiment:** {res_ai.sentiment}")
    st.write(f"**Primary Category:** {res_ai.category}")
    st.write(f"**Key Themes:** {', '.join(res_ai.key_themes)}")
    st.info(f"**AI Suggestion:** {res_ai.action_item}")
    st.write(f"⏱️ **Latency:** {lat_ai:.2f}ms")
    
    # Show accuracy if ground truth provided
    if gt_sentiment and gt_category:
        ai_sent_correct = "✅" if res_ai.sentiment == gt_sentiment else "❌"
        ai_cat_correct = "✅" if res_ai.category == gt_category else "❌"
        st.write(f"**Accuracy Check:** Sentiment {ai_sent_correct} | Category {ai_cat_correct}")
```

**Display AI results:**
- **`with col1:`**: Everything indented here goes in left column
- **`st.subheader()`**: Section heading
- **`st.success()`**: Green success box (good for positive sentiment)
- **`st.write()`**: Regular text display
- **`st.info()`**: Blue info box
- **`', '.join()`**: Converts list to comma-separated string
- **`{lat_ai:.2f}`**: Formats number to 2 decimal places
- **Accuracy check:** Only shown if user provided ground truth (compares prediction vs. expected)

Same pattern for baseline in `col2`.

**Key Difference from Tab 2:**
- **Tab 1:** Optional ground truth (for single test cases) - mainly for visual comparison and quick testing
- **Tab 2:** Ground truth comes from JSON file (for batch testing) - used for systematic accuracy measurement

#### **Tab 2: Batch Comparison**

```python
if st.button("Run Batch Comparison"):
    with open('data/samples.json', 'r') as f:
        samples = json.load(f)
```

**Load test data:**
- Reads all test samples from JSON file

```python
batch_results = []
progress = st.progress(0)
```

**Setup:**
- `batch_results`: Will store all analysis results
- `progress`: Creates a progress bar (0% to 100%)

```python
for i, sample in enumerate(samples):
    text = sample['text']
    truth = sample['ground_truth']
    
    res_ai = ai_engine.analyze(text)
    res_b = baseline_engine.analyze(text)
```

**Process each sample:**
- **`enumerate()`**: Gets both index and item from list
- Analyzes with both engines

```python
ai_acc = 1 if res_ai.sentiment == truth['sentiment'] else 0
b_acc = 1 if res_b.sentiment == truth['sentiment'] else 0
```

**Accuracy calculation:**
- 1 if correct, 0 if wrong
- Compares against ground truth

```python
token_count = len(text.split()) * 1.3
cost = (token_count * 0.002) / 1000
```

**Cost estimation:**
- Estimates tokens (words * 1.3 average)
- Calculates cost (note: uses 0.002, different from comparator.py)

```python
batch_results.append({
    "Feedback": text[:50] + "...",
    "Category": res_ai.category,
    "Sentiment": res_ai.sentiment,
    "Action Item": res_ai.action_item,
    "AI Accuracy": ai_acc,
    "Baseline Accuracy": b_acc,
    "Cost ($)": cost
})
progress.progress((i + 1) / len(samples))
```

**Store results:**
- Creates dictionary with all metrics
- Updates progress bar: `(i + 1) / len(samples)` gives percentage

```python
df = pd.DataFrame(batch_results)
```

**Create dataframe:**
- Converts list of dictionaries to pandas DataFrame
- Enables easy data manipulation and display

```python
m1, m2, m3 = st.columns(3)
m1.metric("AI Accuracy vs Ground Truth", f"{df['AI Accuracy'].mean():.0%}")
m2.metric("Baseline Accuracy", f"{df['Baseline Accuracy'].mean():.0%}")
m3.metric("Total Batch Cost (Azure)", f"${df['Cost ($)'].sum():.4f}")
```

**Display metrics:**
- Three columns for three metrics
- **`df['AI Accuracy'].mean()`**: Calculates average accuracy
- **`{:.0%}`**: Formats as percentage with no decimals
- **`df['Cost ($)'].sum()`**: Sums all costs

```python
neg_feedback = df[df['Sentiment'] == 'Negative']
complaint_chart = neg_feedback['Category'].value_counts().reset_index()
fig = px.bar(complaint_chart, x='Category', y='count', color='Category',
             title="Distribution of Complaints by Category")
st.plotly_chart(fig, use_container_width=True)
```

**Visualization:**
- **`df[df['Sentiment'] == 'Negative']`**: Filters to negative feedback only
- **`value_counts()`**: Counts how many in each category
- **`px.bar()`**: Creates bar chart
- **`st.plotly_chart()`**: Displays interactive chart

---

### **7. `data/samples.json` - Test Dataset**

**Purpose:** Sample customer feedback with known correct answers (ground truth).

```json
[
    {
        "id": 1,
        "text": "The subscription is way too expensive for what it offers. I'm cancelling.",
        "ground_truth": {"sentiment": "Negative", "category": "Pricing"}
    },
    ...
]
```

**Structure:**
- **`id`**: Unique identifier
- **`text`**: Customer feedback to analyze
- **`ground_truth`**: Known correct answer for validation

**Why it's important:** Needed to measure accuracy - we compare predictions against truth.

---

### **8. `requirements.txt` - Python Dependencies**

Lists all external libraries the project needs:

- **`openai>=1.0.0`**: Azure OpenAI client library
- **`pydantic>=2.0.0`**: Data validation
- **`pydantic-settings>=2.0.0`**: Settings management
- **`streamlit>=1.0.0`**: Web framework
- **`pandas>=2.0.0`**: Data manipulation
- **`plotly>=6.0.0`**: Charting library

Install with: `pip install -r requirements.txt`

---

## 🔄 **Complete Data Flow**

### **Scenario 1: Single Feedback Analysis (Tab 1)**

1. **User Input**
   - User types feedback in text area → stored in `user_input` variable
   - **Optional:** User can provide ground truth (expected sentiment/category) in expandable section

2. **AI Analysis Path**
   - `ai_engine.analyze(user_input)` called
   - `ai_analyzer.py` → Creates Azure OpenAI client
   - Builds system prompt + user message
   - Sends HTTP request to Azure OpenAI API
   - API processes with GPT model
   - Returns structured JSON
   - Pydantic validates and converts to `MarketingInsight` object
   - Returns `res_ai` object with sentiment, category, themes, etc.

3. **Baseline Analysis Path**
   - `baseline_engine.analyze(user_input)` called
   - `baseline.py` → Converts text to lowercase
   - Matches keywords against rules dictionary
   - Counts keyword matches per category
   - Selects category with most matches
   - Counts positive/negative keywords
   - Determines sentiment
   - Creates `MarketingInsight` object
   - Returns `res_b` object

4. **Display Results**
   - Both results shown side-by-side
   - User can compare AI vs baseline visually
   - Latency shown for both (AI is slower but smarter)
   - **If ground truth provided:** Shows ✅/❌ indicators for accuracy (sentiment and category match)

**Note:** Without ground truth, this is purely **visual comparison**. Ground truth enables **accuracy measurement** for the single test case.

### **Scenario 2: Batch Comparison (Tab 2)**

1. **Load Test Data**
   - `samples.json` read into memory
   - Contains multiple feedback samples with ground truth

2. **Loop Through Samples**
   - For each sample:
     - Extract `text` and `ground_truth`
     - Run AI analysis → get `res_ai`
     - Run baseline analysis → get `res_b`
     - Compare `res_ai.sentiment` vs `truth['sentiment']` → accuracy score
     - Compare `res_b.sentiment` vs `truth['sentiment']` → accuracy score
     - Estimate cost for AI call
     - Store all metrics in dictionary
     - Add to `batch_results` list

3. **Aggregate Results**
   - Convert list to pandas DataFrame
   - Calculate average accuracy: `df['AI Accuracy'].mean()`
   - Calculate total cost: `df['Cost ($)'].sum()`
   - Filter negative feedback for visualization

4. **Visualization & Display**
   - Show accuracy metrics in columns
   - Create bar chart of complaint categories
   - Display table of action items
   - Show full dataset in expandable section

---

## 🎯 **Key Concepts Explained**

### **1. Deterministic vs Probabilistic**

**Baseline (Deterministic):**
- Same input always produces same output
- Predictable, fast, but limited

**AI (Probabilistic):**
- Uses machine learning
- Can understand context, sarcasm, nuance
- May vary slightly but more accurate overall

### **2. Structured Data (Pydantic)**

**Why use Pydantic?**
- Guarantees data format
- Validates data automatically
- Provides type hints
- Prevents errors from invalid data

**Example:**
```python
# Without Pydantic - might get wrong structure
result = {"sentiment": "Positive"}  # Missing required fields!

# With Pydantic - enforced structure
result = MarketingInsight(
    sentiment="Positive",
    category="Performance",
    key_themes=["fast", "responsive"],
    action_item="Continue current optimization efforts",
    is_urgent=False
)  # All fields required and validated
```

### **3. Streamlit Framework**

**How it works:**
- Each `st.*` function call adds UI element
- Code runs top to bottom when page loads/refreshes
- State is maintained between interactions
- Automatic HTML/CSS/JavaScript generation

**Example flow:**
```python
st.title("My App")           # Renders <h1>My App</h1>
st.button("Click Me")        # Renders button element
if button_clicked:           # Re-runs when clicked
    st.write("Hello!")       # Adds text to page
```

### **4. Ground Truth Validation**

**What is ground truth?**
- Pre-labeled correct answers
- Used to measure accuracy
- Human experts label data beforehand

**Why needed:**
- Can't measure accuracy without knowing correct answer
- Enables fair comparison between methods

---

## 🚀 **How to Use the Project**

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Azure OpenAI:**
   - Create `.env` file with:
     ```
     AZURE_OPENAI_API_KEY=your_key_here
     AZURE_OPENAI_ENDPOINT=https://your-endpoint.openai.azure.com
     AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o
     ```

3. **Run web app:**
   ```bash
   streamlit run main.py
   ```

4. **Or run standalone comparison:**
   ```bash
   python comparator.py
   ```

---

## 💡 **Why This Architecture?**

1. **Separation of Concerns:**
   - `schema.py`: Data structure
   - `config.py`: Configuration
   - `ai_analyzer.py`: AI logic
   - `baseline.py`: Rule logic
   - `main.py`: UI
   - Each file has one clear purpose

2. **Reusability:**
   - Analyzers can be used independently
   - Schema ensures consistency
   - Config centralizes settings

3. **Testability:**
   - Each component can be tested separately
   - Comparator provides benchmarking
   - Easy to add new analyzers

4. **Maintainability:**
   - Clear file structure
   - Easy to modify one part without affecting others
   - Type hints help catch errors early

---

This project demonstrates the power of AI in understanding natural language compared to traditional keyword-based approaches!

