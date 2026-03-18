"""
SummEval Training Data Generator
Iterative prompt tuning -> batch generation via Qwen3.5 API.

The task: given a news article, rate how well a machine summary captures it.
MTEB evaluates by: cosine_sim(embed(machine_summary), embed(human_summary)) 
should correlate with human quality scores (coherence, consistency, fluency, relevance).

So we need training pairs where:
- (article, good_summary) -> high similarity
- (article, bad_summary) -> lower similarity
- (good_summary, human_reference) -> high similarity
- (bad_summary, human_reference) -> lower similarity

Training format: contrastive triplets (anchor, positive, negative) with scores.
"""

import json
import sys
import time
import httpx
from pathlib import Path

QWEN_API = "https://qwen-api.jina.ai/v1/chat/completions"
OUTPUT_DIR = Path(__file__).parent / "output" / "summeval"

# ============================================================
# SYSTEM PROMPTS TO TEST - iterate on these
# ============================================================

SYSTEM_PROMPTS = {
    "v1_basic": """You are a news summarization quality expert. You generate realistic training data for evaluating summary quality.

You will produce a JSON object with:
1. A news article (200-400 words, CNN/DailyMail style)
2. One high-quality human reference summary (2-3 sentences, captures key facts)
3. Multiple machine-generated summaries of varying quality

Each machine summary gets 4 scores (1.0-5.0):
- coherence: logical flow, well-structured
- consistency: factually matches the article, no hallucinations
- fluency: grammatical, readable
- relevance: captures the most important information

Quality distribution MUST be wide:
- At least 1 excellent (avg 4.5+): accurate, fluent, complete
- At least 1 mediocre (avg 2.5-3.5): missing info or slightly off
- At least 1 poor (avg 1.0-2.0): factual errors, incoherent, or irrelevant""",

    "v2_targeted": """You are generating training data to improve embedding models' ability to distinguish summary quality.

The key insight: a good embedding model should place high-quality summaries CLOSER to the source article and human reference summary in embedding space, and low-quality summaries FURTHER away.

Generate data that teaches this discrimination. Low-quality summaries should fail in SPECIFIC, identifiable ways:
- Hallucinated facts (names, numbers, events that aren't in the article)
- Missing the main point (focuses on minor detail)
- Garbled syntax (fragments, run-ons)
- Contradiction (says opposite of article)
- Generic/vague (could describe any article)

High-quality summaries should:
- Capture the main event/finding/decision
- Include key entities (names, organizations, numbers)
- Be concise but complete
- Match the article's tone""",

    "v3_contrastive": """You generate contrastive pairs for training text embeddings. Your goal: create examples where semantic similarity between texts SHOULD correlate with summary quality scores.

Critical requirements:
1. The ARTICLE must be a realistic news article with specific facts, names, numbers, dates
2. GOOD summaries capture these specifics accurately
3. BAD summaries fail in ways that change the MEANING (not just style):
   - Wrong numbers: "increased 15%" when article says "decreased 3%"
   - Wrong entities: attributes actions to wrong person/org
   - Missing cause: describes effect without the stated cause
   - Temporal errors: wrong sequence of events
   - Fabricated details: adds facts not in article

These semantic failures should make bad summaries genuinely LESS SIMILAR to the article in embedding space. Style differences alone (formal vs informal) should NOT determine quality.""",
}

USER_PROMPT_TEMPLATE = """Generate a news article about {topic} and {n} summaries of varying quality.

Output valid JSON only:
{{
  "article": "full article text (200-400 words)",
  "human_summary": "2-3 sentence reference summary capturing key facts",
  "machine_summaries": [
    {{
      "text": "summary text",
      "coherence": 1.0-5.0,
      "consistency": 1.0-5.0,
      "fluency": 1.0-5.0,
      "relevance": 1.0-5.0
    }}
  ]
}}

Requirements:
- Article must have specific names, numbers, dates, organizations
- Include exactly 1 summary scoring avg 4.5+, 1 scoring 2.5-3.5, 1 scoring 1.0-2.0
- Poor summaries must have FACTUAL errors, not just stylistic issues
- No markdown, no explanation, just JSON"""


def call_qwen(system_prompt: str, user_prompt: str, max_tokens: int = 4000) -> tuple[str, float]:
    """Call Qwen3.5, return (content, latency_seconds)."""
    t0 = time.time()
    try:
        resp = httpx.post(
            QWEN_API,
            json={
                "model": "qwen3.5",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "max_tokens": max_tokens,
                "temperature": 0.7,
                "top_p": 0.85,
            },
            timeout=120.0,
        )
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"]
        latency = time.time() - t0
        
        # Strip thinking tags
        if "</think>" in content:
            content = content.split("</think>")[-1].strip()
        if content.startswith("```"):
            content = "\n".join(content.split("\n")[1:])
        if content.endswith("```"):
            content = content[:-3].strip()
        return content, latency
    except Exception as e:
        return f"ERROR: {e}", time.time() - t0


def validate_sample(data: dict) -> list[str]:
    """Validate a generated sample, return list of issues."""
    issues = []
    
    if "article" not in data:
        issues.append("missing article")
        return issues
    if "human_summary" not in data:
        issues.append("missing human_summary")
    if "machine_summaries" not in data:
        issues.append("missing machine_summaries")
        return issues
    
    article = data["article"]
    if len(article.split()) < 100:
        issues.append(f"article too short ({len(article.split())} words)")
    if len(article.split()) > 600:
        issues.append(f"article too long ({len(article.split())} words)")
    
    summaries = data["machine_summaries"]
    if len(summaries) < 3:
        issues.append(f"only {len(summaries)} summaries (need >=3)")
    
    scores = []
    for i, s in enumerate(summaries):
        for dim in ["coherence", "consistency", "fluency", "relevance"]:
            if dim not in s:
                issues.append(f"summary[{i}] missing {dim}")
            elif not (1.0 <= s[dim] <= 5.0):
                issues.append(f"summary[{i}].{dim}={s[dim]} out of range")
        avg = sum(s.get(d, 3) for d in ["coherence", "consistency", "fluency", "relevance"]) / 4
        scores.append(avg)
    
    if scores:
        if max(scores) < 4.0:
            issues.append(f"no high-quality summary (max avg={max(scores):.1f})")
        if min(scores) > 2.5:
            issues.append(f"no low-quality summary (min avg={min(scores):.1f})")
        score_range = max(scores) - min(scores)
        if score_range < 2.0:
            issues.append(f"quality range too narrow ({score_range:.1f})")
    
    return issues


def to_training_triplets(data: dict) -> list[dict]:
    """Convert to contrastive training triplets."""
    article = data["article"]
    human_ref = data.get("human_summary", "")
    summaries = data["machine_summaries"]
    
    # Sort by average quality
    for s in summaries:
        s["_avg"] = sum(s.get(d, 3) for d in ["coherence", "consistency", "fluency", "relevance"]) / 4
    summaries.sort(key=lambda s: s["_avg"], reverse=True)
    
    triplets = []
    
    # Triplet type 1: article as anchor, good vs bad summary
    if len(summaries) >= 2:
        best = summaries[0]
        worst = summaries[-1]
        if best["_avg"] - worst["_avg"] > 1.0:
            triplets.append({
                "anchor": article,
                "positive": best["text"],
                "negative": worst["text"],
                "pos_score": round(best["_avg"], 2),
                "neg_score": round(worst["_avg"], 2),
                "type": "article_anchor",
            })
    
    # Triplet type 2: human reference as anchor
    if human_ref and len(summaries) >= 2:
        best = summaries[0]
        worst = summaries[-1]
        if best["_avg"] - worst["_avg"] > 1.0:
            triplets.append({
                "anchor": human_ref,
                "positive": best["text"],
                "negative": worst["text"],
                "pos_score": round(best["_avg"], 2),
                "neg_score": round(worst["_avg"], 2),
                "type": "reference_anchor",
            })
    
    # Triplet type 3: pairwise between adjacent quality levels
    for i in range(len(summaries) - 1):
        hi = summaries[i]
        lo = summaries[i + 1]
        if hi["_avg"] - lo["_avg"] > 0.5:
            triplets.append({
                "anchor": article,
                "positive": hi["text"],
                "negative": lo["text"],
                "pos_score": round(hi["_avg"], 2),
                "neg_score": round(lo["_avg"], 2),
                "type": "pairwise",
            })
    
    return triplets


def test_prompt(system_version: str, topic: str, n_summaries: int = 5):
    """Test a single prompt variant and show results."""
    system_prompt = SYSTEM_PROMPTS[system_version]
    user_prompt = USER_PROMPT_TEMPLATE.format(topic=topic, n=n_summaries)
    
    print(f"\n{'='*70}")
    print(f"Testing: system={system_version}, topic='{topic}', n={n_summaries}")
    print(f"{'='*70}")
    
    raw, latency = call_qwen(system_prompt, user_prompt)
    print(f"Latency: {latency:.1f}s")
    
    if raw.startswith("ERROR"):
        print(f"API error: {raw}")
        return None
    
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"JSON parse error: {e}")
        print(f"Raw output (first 500 chars): {raw[:500]}")
        return None
    
    # Validate
    issues = validate_sample(data)
    if issues:
        print(f"Validation issues: {issues}")
    else:
        print("Validation: PASS")
    
    # Show article snippet
    article = data.get("article", "")
    print(f"\nArticle ({len(article.split())} words): {article[:150]}...")
    
    # Show human reference
    human_ref = data.get("human_summary", "N/A")
    print(f"Human ref: {human_ref[:150]}...")
    
    # Show summaries with scores
    print(f"\nMachine summaries ({len(data.get('machine_summaries', []))}):")
    for i, s in enumerate(data.get("machine_summaries", [])):
        avg = sum(s.get(d, 0) for d in ["coherence", "consistency", "fluency", "relevance"]) / 4
        print(f"  [{i}] avg={avg:.1f} (coh={s.get('coherence',0):.0f} con={s.get('consistency',0):.0f} "
              f"flu={s.get('fluency',0):.0f} rel={s.get('relevance',0):.0f})")
        print(f"      {s.get('text', '')[:120]}...")
    
    # Convert to triplets
    triplets = to_training_triplets(data)
    print(f"\nTraining triplets: {len(triplets)}")
    for t in triplets:
        print(f"  [{t['type']}] pos={t['pos_score']:.1f} neg={t['neg_score']:.1f}")
    
    return data


def batch_generate(system_version: str, topics: list[str], n_summaries: int = 5,
                   output_file: str = "batch_output.json"):
    """Batch generate with a fixed system prompt."""
    system_prompt = SYSTEM_PROMPTS[system_version]
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    results = []
    all_triplets = []
    
    for i, topic in enumerate(topics):
        user_prompt = USER_PROMPT_TEMPLATE.format(topic=topic, n=n_summaries)
        print(f"[{i+1}/{len(topics)}] topic='{topic}'... ", end="", flush=True)
        
        raw, latency = call_qwen(system_prompt, user_prompt)
        
        if raw.startswith("ERROR"):
            print(f"FAILED ({latency:.1f}s)")
            continue
        
        try:
            data = json.loads(raw)
            issues = validate_sample(data)
            triplets = to_training_triplets(data)
            all_triplets.extend(triplets)
            results.append({"topic": topic, "data": data, "issues": issues})
            print(f"OK - {len(triplets)} triplets, {len(issues)} issues ({latency:.1f}s)")
        except json.JSONDecodeError:
            print(f"JSON ERROR ({latency:.1f}s)")
    
    # Save
    out = OUTPUT_DIR / output_file
    with open(out, "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    triplet_file = OUTPUT_DIR / output_file.replace(".json", "_triplets.json")
    with open(triplet_file, "w") as f:
        json.dump(all_triplets, f, indent=2, ensure_ascii=False)
    
    print(f"\nDone: {len(results)} articles, {len(all_triplets)} triplets")
    print(f"  Raw: {out}")
    print(f"  Triplets: {triplet_file}")
    
    # Stats
    valid = [r for r in results if not r["issues"]]
    print(f"  Valid: {len(valid)}/{len(results)} ({100*len(valid)/max(len(results),1):.0f}%)")
    
    return results, all_triplets


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", action="store_true", help="Test one sample per system prompt")
    parser.add_argument("--prompt", default="v3_contrastive", choices=list(SYSTEM_PROMPTS.keys()))
    parser.add_argument("--topic", default="technology company earnings report")
    parser.add_argument("--n", type=int, default=5, help="Number of summaries per article")
    parser.add_argument("--batch", action="store_true", help="Run batch generation")
    parser.add_argument("--batch-size", type=int, default=10, help="Number of articles in batch")
    args = parser.parse_args()
    
    if args.test:
        # Test all system prompts on same topic
        for version in SYSTEM_PROMPTS:
            test_prompt(version, args.topic, args.n)
    elif args.batch:
        topics = [
            "tech company quarterly earnings", "climate summit agreement",
            "sports championship final", "medical trial results",
            "election results announcement", "hurricane aftermath",
            "space mission launch", "economic indicators report",
            "cybersecurity data breach", "education policy reform",
            "renewable energy milestone", "trade deal signing",
            "pandemic variant discovery", "AI regulation proposal",
            "housing market crash", "immigration court ruling",
            "military operation update", "wildlife conservation success",
            "corporate acquisition deal", "cryptocurrency exchange collapse",
        ][:args.batch_size]
        batch_generate(args.prompt, topics, args.n)
    else:
        test_prompt(args.prompt, args.topic, args.n)
