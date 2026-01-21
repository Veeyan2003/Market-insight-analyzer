import streamlit as st
import pandas as pd
import plotly.express as px
import time
import json
from ai_analyzer import AIAnalyzer
from baseline import BaselineAnalyzer

# 1. PAGE SETUP (Professional Branding)
st.set_page_config(page_title="Marketing Insights Analyzer", layout="wide")
st.title("🎯 Marketing Insights Analyzer: AI vs. Baseline")
st.markdown("""
**Objective:** Convert raw customer feedback into structured marketing insights using Azure OpenAI 
and compare it against a local deterministic baseline.
""")

# 2. INITIALIZE ENGINES
ai_engine = AIAnalyzer()
baseline_engine = BaselineAnalyzer()

tab1, tab2 = st.tabs(["🧪 Phase 1 & 2: Single Test", "📊 Phase 3: Comparative Analysis"])

# --- PHASE 1 & 2: SINGLE INPUT ANALYSIS ---
with tab1:
    st.header("Individual Feedback Insight Extraction")
    user_input = st.text_area("Input Raw Customer Feedback:", 
                              placeholder="e.g., The UI is great but the monthly cost is too high and it lags on mobile.",
                              height=150)
    
    # Optional ground truth input for accuracy measurement
    with st.expander("🔍 Optional: Provide Ground Truth (for accuracy measurement)"):
        st.markdown("*If you know the correct sentiment and category, provide them to see accuracy.*")
        col_gt1, col_gt2 = st.columns(2)
        with col_gt1:
            gt_sentiment = st.selectbox("Expected Sentiment:", ["", "Positive", "Negative", "Neutral"], index=0)
        with col_gt2:
            gt_category = st.selectbox("Expected Category:", ["", "Pricing", "UI/UX", "Performance", "Support"], index=0)
    
    if st.button("Generate Insights"):
        if user_input:
            col1, col2 = st.columns(2)
            
            # Start Timing for Phase 3 (Speed/Latency)
            start_ai = time.perf_counter()
            res_ai = ai_engine.analyze(user_input)
            lat_ai = (time.perf_counter() - start_ai) * 1000
            
            start_b = time.perf_counter()
            res_b = baseline_engine.analyze(user_input)
            lat_b = (time.perf_counter() - start_b) * 1000
            
            with col1:
                st.subheader("🤖 Phase 1: Azure OpenAI (Probabilistic)")
                st.success(f"**Sentiment:** {res_ai.sentiment}")
                st.write(f"**Primary Category:** {res_ai.category}")
                # CAPABILITY: Extract Key Themes
                st.write(f"**Key Themes:** {', '.join(res_ai.key_themes)}")
                # CAPABILITY: Generate Improvement Suggestions
                st.info(f"**AI Suggestion:** {res_ai.action_item}")
                st.write(f"⏱️ **Latency:** {lat_ai:.2f}ms")
                
                # Show accuracy if ground truth provided
                if gt_sentiment and gt_category:
                    ai_sent_correct = "✅" if res_ai.sentiment == gt_sentiment else "❌"
                    ai_cat_correct = "✅" if res_ai.category == gt_category else "❌"
                    st.write(f"**Accuracy Check:** Sentiment {ai_sent_correct} | Category {ai_cat_correct}")

            with col2:
                st.subheader("🛠️ Phase 2: Baseline (Deterministic)")
                st.write(f"**Sentiment:** {res_b.sentiment}")
                st.write(f"**Category:** {res_b.category}")
                st.write("**Method:** Keyword & Rule-based classification")
                st.write(f"⏱️ **Latency:** {lat_b:.2f}ms")
                st.warning("Baseline relies on hardcoded patterns and lacks semantic nuance.")
                
                # Show accuracy if ground truth provided
                if gt_sentiment and gt_category:
                    b_sent_correct = "✅" if res_b.sentiment == gt_sentiment else "❌"
                    b_cat_correct = "✅" if res_b.category == gt_category else "❌"
                    st.write(f"**Accuracy Check:** Sentiment {b_sent_correct} | Category {b_cat_correct}")
        else:
            st.error("Please enter feedback to analyze.")

# --- PHASE 3: FULL COMPARATIVE ANALYSIS ---
with tab2:
    st.header("Performance Benchmarking & Capability Validation")
    st.markdown("Measuring **Cost, Speed, Accuracy, and Consistency** across 50+ reviews.")
    
    if st.button("Run Batch Comparison"):
        try:
            with open('data/samples.json', 'r') as f:
                samples = json.load(f)
            
            batch_results = []
            progress = st.progress(0)
            
            for i, sample in enumerate(samples):
                text = sample['text']
                truth = sample['ground_truth']
                
                # Analyze with both
                res_ai = ai_engine.analyze(text)
                res_b = baseline_engine.analyze(text)
                
                # Metric Calculations
                ai_acc = 1 if res_ai.sentiment == truth['sentiment'] else 0
                b_acc = 1 if res_b.sentiment == truth['sentiment'] else 0
                # Cost Calculation (Input + Output Token Estimation)
                token_count = len(text.split()) * 1.3
                cost = (token_count * 0.002) / 1000 
                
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

            df = pd.DataFrame(batch_results)

            # 1. DISPLAY METRICS (Phase 3 Requirements)
            m1, m2, m3 = st.columns(3)
            m1.metric("AI Accuracy vs Ground Truth", f"{df['AI Accuracy'].mean():.0%}")
            m2.metric("Baseline Accuracy", f"{df['Baseline Accuracy'].mean():.0%}")
            m3.metric("Total Batch Cost (Azure)", f"${df['Cost ($)'].sum():.4f}")

            st.divider()

            # 2. CAPABILITY: Identify Common Complaints
            st.subheader("🚨 System Capability: Identifying Common Complaints")
            neg_feedback = df[df['Sentiment'] == 'Negative']
            if not neg_feedback.empty:
                complaint_chart = neg_feedback['Category'].value_counts().reset_index()
                fig = px.bar(complaint_chart, x='Category', y='count', color='Category',
                             title="Distribution of Complaints by Category")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.write("No negative feedback found in this batch.")

            # 3. CAPABILITY: Structured Suggestions
            st.subheader("💡 System Capability: Actionable Marketing Suggestions")
            st.table(df[['Category', 'Action Item']].head(10))

            # 4. CAPABILITY: Structure Output for Downstream Use
            with st.expander("View Full Benchmarking Dataset (Structured Data)"):
                st.dataframe(df)

        except Exception as e:
            st.error(f"Error during batch process: {e}")