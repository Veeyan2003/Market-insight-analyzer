import time
import json
from baseline import BaselineAnalyzer
from ai_analyzer import AIAnalyzer

class MetricsComparator:
    def __init__(self):
        self.baseline = BaselineAnalyzer()
        self.ai = AIAnalyzer()
        # Pricing for gpt-5.2-chat as of Jan 2026: ~$1.75 per 1M input tokens
        self.cost_per_1k_tokens = 0.00175 

    def run_comparison(self, data_path: str):
        with open(data_path, 'r') as f:
            samples = json.load(f)

        results = []
        for sample in samples:
            text = sample['text']
            truth = sample['ground_truth']

            # 1. Measure Baseline
            start_b = time.perf_counter()
            res_b = self.baseline.analyze(text)
            lat_b = (time.perf_counter() - start_b) * 1000 # ms

            # 2. Measure AI
            start_ai = time.perf_counter()
            res_ai = self.ai.analyze(text)
            lat_ai = (time.perf_counter() - start_ai) * 1000 # ms

            # 3. Calculate Accuracy
            results.append({
                "text": text[:30] + "...",
                "baseline_match": res_b.sentiment == truth['sentiment'],
                "ai_match": res_ai.sentiment == truth['sentiment'],
                "latency_ms": {"baseline": lat_b, "ai": lat_ai},
                "cost_est": (len(text.split()) * 1.3 * self.cost_per_1k_tokens) / 1000
            })
        
        self.print_report(results)

    def print_report(self, results):
        b_acc = sum(1 for r in results if r['baseline_match']) / len(results)
        ai_acc = sum(1 for r in results if r['ai_match']) / len(results)
        
        print("\n--- FINAL COMPARISON REPORT ---")
        print(f"Baseline Accuracy: {b_acc:.2%}")
        print(f"AI Accuracy:       {ai_acc:.2%}")
        print(f"Avg AI Latency:    {sum(r['latency_ms']['ai'] for r in results)/len(results):.2f} ms")
        print(f"Total Est. Cost:   ${sum(r['cost_est'] for r in results):.5f}")

if __name__ == "__main__":
    comparator = MetricsComparator()
    comparator.run_comparison('data/samples.json')