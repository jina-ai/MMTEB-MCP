"""
MMTEB Training Data Generator
Uses MMTEB API to find weak tasks, then Qwen3.5 to generate synthetic training pairs.
Focus: high-leverage tasks per the per-type-mean scoring system.
"""

import json
import time
import random
import argparse
import httpx
from pathlib import Path

MMTEB_API = "https://mmteb-api.jina.ai"
QWEN_API = "https://qwen-api.jina.ai/v1/chat/completions"
MODEL_NAME = "jinaai__jina-embeddings-v5-text-small"
BENCHMARK = "MTEB(eng, v2)"
OUTPUT_DIR = Path(__file__).parent / "output"

# Task-specific generation configs
TASK_CONFIGS = {
    "SummEvalSummarization.v2": {
        "type": "summarization_quality",
        "description": "Generate news article + summary pairs with quality ratings",
        "prompt_template": """Generate a realistic news article and {num_summaries} different summaries of varying quality.

The article should be about {topic} and be 200-400 words.

For each summary, rate it on 4 dimensions (1-5 scale):
- coherence: logical flow and structure
- consistency: factually consistent with article
- fluency: grammatical and readable
- relevance: captures key information

Output JSON:
{{
  "article": "...",
  "summaries": [
    {{"text": "...", "coherence": N, "consistency": N, "fluency": N, "relevance": N}},
    ...
  ]
}}

Make the quality range wide: include at least one excellent summary (all 4-5), one mediocre (2-3), and one poor (1-2). Poor summaries should have specific flaws: factual errors, missing key points, grammatical issues, or incoherent structure.

Output ONLY valid JSON, no markdown.""",
        "topics": [
            "technology company earnings", "climate change policy", "sports championship",
            "medical research breakthrough", "political election", "natural disaster",
            "space exploration", "economic recession", "cybersecurity breach",
            "education reform", "renewable energy", "international trade",
            "pandemic response", "artificial intelligence regulation", "housing market",
            "immigration policy", "military conflict", "environmental conservation",
            "corporate merger", "cryptocurrency regulation", "supply chain disruption",
            "labor strike", "scientific discovery", "infrastructure spending",
            "social media controversy", "food safety recall", "aviation incident",
            "pharmaceutical approval", "diplomatic summit", "court ruling"
        ],
        "num_summaries": 5,
        "samples_per_topic": 3,
    },
    "TwitterSemEval2015": {
        "type": "paraphrase_detection",
        "description": "Generate tweet pairs with paraphrase labels",
        "prompt_template": """Generate {n} pairs of tweets about {topic}. Each pair should have a label:
- 1 = paraphrase (same meaning, different wording)
- 0 = not paraphrase (related topic but different meaning)

Make tweets realistic: informal language, hashtags, abbreviations, emojis, 280 chars max.
Mix of paraphrase and non-paraphrase pairs (roughly 50/50).

Output JSON array:
[
  {{"tweet1": "...", "tweet2": "...", "label": 0_or_1}},
  ...
]

Output ONLY valid JSON, no markdown.""",
        "topics": [
            "breaking news event", "product launch", "celebrity gossip",
            "sports score", "weather alert", "political opinion",
            "movie review", "tech announcement", "stock market move",
            "viral trend", "concert or festival", "food recommendation",
            "travel experience", "fitness achievement", "gaming update",
            "meme reference", "work complaint", "relationship advice",
            "pet photo caption", "holiday greeting"
        ],
        "n": 10,
        "samples_per_topic": 3,
    },
    "StackExchangeClustering.v2": {
        "type": "topic_clustering",
        "description": "Generate StackExchange-style Q&A titles for clustering",
        "prompt_template": """Generate {n} StackExchange-style question titles across exactly {k} distinct technical topics.

Topics should be clearly different from each other (e.g., "Python debugging", "Linux networking", "SQL optimization", "React hooks", "Docker deployment").

Each question should:
- Be a realistic StackExchange title (concise, specific)
- Clearly belong to one topic
- Vary in phrasing (don't use the same template)

Output JSON:
{{
  "topics": ["topic1", "topic2", ...],
  "questions": [
    {{"title": "...", "topic": "topic1"}},
    ...
  ]
}}

Output ONLY valid JSON, no markdown.""",
        "n": 50,
        "k": 8,
        "samples_per_topic": 3,
        "topics": ["batch1", "batch2", "batch3"],
    },
    "FiQA2018": {
        "type": "financial_qa",
        "description": "Generate financial question-answer pairs with hard negatives",
        "prompt_template": """Generate {n} financial question-answer pairs with hard negatives.

Each item has:
- query: a real-world financial question (investment, banking, tax, retirement, etc.)
- positive: a passage that directly answers the question (2-4 sentences)
- hard_negative: a passage that is topically related but does NOT answer the question

Hard negatives should be tricky: same financial domain, similar terminology, but different information or answering a different aspect.

Topics: {topic}

Output JSON array:
[
  {{"query": "...", "positive": "...", "hard_negative": "..."}},
  ...
]

Output ONLY valid JSON, no markdown.""",
        "n": 10,
        "topics": [
            "stock investing and portfolio management",
            "personal banking and credit cards",
            "tax planning and deductions",
            "retirement and 401k",
            "real estate investment",
            "cryptocurrency and digital assets",
            "insurance and risk management",
            "corporate finance and M&A",
            "bonds and fixed income",
            "forex and international markets"
        ],
        "samples_per_topic": 3,
    },
    "AskUbuntuDupQuestions": {
        "type": "duplicate_detection",
        "description": "Generate Ubuntu/Linux question pairs for duplicate detection",
        "prompt_template": """Generate {n} pairs of Ubuntu/Linux technical support questions.

Each pair should have a label:
- 1 = duplicate (same underlying problem, different wording)
- 0 = not duplicate (related topic but different problem)

Questions should be realistic AskUbuntu style: specific error messages, version numbers, hardware details.
Mix of duplicate and non-duplicate (roughly 50/50).

Topics: {topic}

Output JSON array:
[
  {{"q1": "...", "q2": "...", "label": 0_or_1}},
  ...
]

Output ONLY valid JSON, no markdown.""",
        "n": 10,
        "topics": [
            "package manager apt/dpkg issues",
            "WiFi and network configuration",
            "boot and GRUB problems",
            "display and GPU drivers",
            "file permissions and ownership",
            "disk partitioning and mounting",
            "sound and audio issues",
            "SSH and remote access",
            "Docker and containerization",
            "Python/Node.js environment setup"
        ],
        "samples_per_topic": 3,
    },
}


def call_qwen(prompt: str, max_tokens: int = 4000, retries: int = 3) -> str:
    """Call Qwen3.5 API with retry."""
    for attempt in range(retries):
        try:
            resp = httpx.post(
                QWEN_API,
                json={
                    "model": "qwen3.5",
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": max_tokens,
                    "temperature": 0.8,
                    "top_p": 0.9,
                },
                timeout=120.0,
            )
            resp.raise_for_status()
            content = resp.json()["choices"][0]["message"]["content"]
            # Strip thinking tags if present
            if "</think>" in content:
                content = content.split("</think>")[-1].strip()
            # Strip markdown code blocks
            if content.startswith("```"):
                content = "\n".join(content.split("\n")[1:])
            if content.endswith("```"):
                content = content[:-3].strip()
            return content
        except Exception as e:
            print(f"  Attempt {attempt+1} failed: {e}")
            if attempt < retries - 1:
                time.sleep(5)
    return ""


def get_weak_tasks(top_n: int = 15) -> list[dict]:
    """Get weakest tasks from MMTEB API."""
    url = f"{MMTEB_API}/benchmarks/{BENCHMARK}/weaknesses/{MODEL_NAME}?top_n={top_n}"
    resp = httpx.get(url, timeout=30)
    return resp.json()


def generate_for_task(task_name: str, config: dict, num_batches: int | None = None):
    """Generate training data for a specific task."""
    output_dir = OUTPUT_DIR / task_name
    output_dir.mkdir(parents=True, exist_ok=True)

    topics = config.get("topics", ["general"])
    samples_per = config.get("samples_per_topic", 3)
    if num_batches:
        samples_per = min(samples_per, num_batches)

    total = 0
    all_data = []

    for topic in topics:
        for batch_idx in range(samples_per):
            prompt_kwargs = {k: v for k, v in config.items()
                           if k not in ("type", "description", "prompt_template", "topics", "samples_per_topic")}
            prompt_kwargs["topic"] = topic

            prompt = config["prompt_template"].format(**prompt_kwargs)
            print(f"  [{task_name}] topic='{topic}' batch={batch_idx+1}/{samples_per}...")

            raw = call_qwen(prompt, max_tokens=4000)
            if not raw:
                print(f"    FAILED")
                continue

            try:
                data = json.loads(raw)
                all_data.append({"topic": topic, "batch": batch_idx, "data": data})
                if isinstance(data, list):
                    total += len(data)
                elif isinstance(data, dict) and "summaries" in data:
                    total += len(data["summaries"])
                elif isinstance(data, dict) and "questions" in data:
                    total += len(data["questions"])
                else:
                    total += 1
                print(f"    OK (running total: {total})")
            except json.JSONDecodeError as e:
                # Save raw for debugging
                (output_dir / f"raw_{topic}_{batch_idx}.txt").write_text(raw)
                print(f"    JSON parse error: {e}, saved raw")

    # Save all data
    out_file = output_dir / "generated.json"
    with open(out_file, "w") as f:
        json.dump(all_data, f, indent=2, ensure_ascii=False)
    print(f"  [{task_name}] Done: {total} samples -> {out_file}")
    return total


def convert_to_training_format(task_name: str, config: dict):
    """Convert generated data to standard training format (triplets or pairs)."""
    input_file = OUTPUT_DIR / task_name / "generated.json"
    if not input_file.exists():
        return

    with open(input_file) as f:
        all_data = json.load(f)

    training_pairs = []
    task_type = config["type"]

    if task_type == "summarization_quality":
        for batch in all_data:
            d = batch["data"]
            article = d["article"]
            summaries = sorted(d["summaries"],
                             key=lambda s: sum([s.get("coherence",3), s.get("consistency",3),
                                               s.get("fluency",3), s.get("relevance",3)]),
                             reverse=True)
            # Contrastive pairs: good summary vs bad summary (anchored on article)
            if len(summaries) >= 2:
                best = summaries[0]
                worst = summaries[-1]
                best_score = sum([best.get("coherence",3), best.get("consistency",3),
                                 best.get("fluency",3), best.get("relevance",3)]) / 4
                worst_score = sum([worst.get("coherence",3), worst.get("consistency",3),
                                  worst.get("fluency",3), worst.get("relevance",3)]) / 4
                training_pairs.append({
                    "anchor": article,
                    "positive": best["text"],
                    "negative": worst["text"],
                    "score_positive": best_score,
                    "score_negative": worst_score,
                    "task": "summarization",
                })
                # Also pairs between adjacent quality levels
                for i in range(len(summaries) - 1):
                    s_hi = summaries[i]
                    s_lo = summaries[i+1]
                    hi_score = sum([s_hi.get("coherence",3), s_hi.get("consistency",3),
                                   s_hi.get("fluency",3), s_hi.get("relevance",3)]) / 4
                    lo_score = sum([s_lo.get("coherence",3), s_lo.get("consistency",3),
                                   s_lo.get("fluency",3), s_lo.get("relevance",3)]) / 4
                    if hi_score > lo_score:
                        training_pairs.append({
                            "anchor": article,
                            "positive": s_hi["text"],
                            "negative": s_lo["text"],
                            "score_positive": hi_score,
                            "score_negative": lo_score,
                            "task": "summarization",
                        })

    elif task_type == "paraphrase_detection":
        for batch in all_data:
            for pair in batch["data"]:
                training_pairs.append({
                    "text1": pair["tweet1"],
                    "text2": pair["tweet2"],
                    "label": pair["label"],
                    "task": "paraphrase",
                })

    elif task_type == "financial_qa":
        for batch in all_data:
            for item in batch["data"]:
                training_pairs.append({
                    "query": item["query"],
                    "positive": item["positive"],
                    "negative": item["hard_negative"],
                    "task": "retrieval",
                })

    elif task_type == "duplicate_detection":
        for batch in all_data:
            for pair in batch["data"]:
                training_pairs.append({
                    "text1": pair["q1"],
                    "text2": pair["q2"],
                    "label": pair["label"],
                    "task": "duplicate_detection",
                })

    elif task_type == "topic_clustering":
        for batch in all_data:
            d = batch["data"]
            for q in d.get("questions", []):
                training_pairs.append({
                    "text": q["title"],
                    "cluster": q["topic"],
                    "task": "clustering",
                })

    out_file = OUTPUT_DIR / task_name / "training_pairs.json"
    with open(out_file, "w") as f:
        json.dump(training_pairs, f, indent=2, ensure_ascii=False)
    print(f"  [{task_name}] Converted {len(training_pairs)} training pairs -> {out_file}")
    return len(training_pairs)


def main():
    parser = argparse.ArgumentParser(description="Generate MMTEB training data")
    parser.add_argument("--tasks", nargs="*", help="Specific tasks to generate for (default: all configured)")
    parser.add_argument("--batches", type=int, default=None, help="Override samples_per_topic")
    parser.add_argument("--list-weak", action="store_true", help="Just list weak tasks and exit")
    parser.add_argument("--convert-only", action="store_true", help="Only convert existing data to training format")
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if args.list_weak:
        print("Fetching weak tasks from MMTEB API...")
        result = get_weak_tasks(20)
        weak = result.get("weaknesses", result) if isinstance(result, dict) else result
        for w in weak:
            configured = "✓" if w["task_name"] in TASK_CONFIGS else " "
            print(f"  [{configured}] {w['task_name']:45s} pctile={w['percentile']:5.1f}%  score={w['score']:6.2f}  type={w.get('task_type','?')}")
        return

    tasks = args.tasks or list(TASK_CONFIGS.keys())
    tasks = [t for t in tasks if t in TASK_CONFIGS]

    if not tasks:
        print("No configured tasks to generate for. Available:", list(TASK_CONFIGS.keys()))
        return

    # Priority order (by per-type-mean impact)
    priority = ["SummEvalSummarization.v2", "TwitterSemEval2015", "AskUbuntuDupQuestions",
                "StackExchangeClustering.v2", "FiQA2018"]
    tasks = sorted(tasks, key=lambda t: priority.index(t) if t in priority else 999)

    print(f"Generating training data for {len(tasks)} tasks: {tasks}")
    print(f"Using Qwen3.5 API at {QWEN_API}")
    print(f"Output: {OUTPUT_DIR}")
    print()

    for task_name in tasks:
        config = TASK_CONFIGS[task_name]
        print(f"\n{'='*60}")
        print(f"Task: {task_name} ({config['description']})")
        print(f"{'='*60}")

        if not args.convert_only:
            generate_for_task(task_name, config, args.batches)

        convert_to_training_format(task_name, config)

    print("\n\nDone! Training data in:", OUTPUT_DIR)


if __name__ == "__main__":
    main()
