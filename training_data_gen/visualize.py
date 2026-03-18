"""Visualize system prompt + generated data as a clean infographic."""
import json
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import numpy as np

# Colors
BG = '#0f172a'
CARD_BG = '#1e293b'
CARD_BORDER = '#334155'
GREEN = '#4ade80'
ORANGE = '#f97316'
RED = '#ef4444'
BLUE = '#60a5fa'
CYAN = '#22d3ee'
WHITE = '#f8fafc'
GRAY = '#94a3b8'
YELLOW = '#fbbf24'

def score_color(avg):
    if avg >= 4.5: return GREEN
    if avg >= 3.5: return BLUE
    if avg >= 2.5: return ORANGE
    return RED

def wrap(text, width=80):
    return "\n".join(textwrap.wrap(text, width))

def draw():
    data_path = Path(__file__).parent / "output" / "summeval" / "batch_output.json"
    with open(data_path) as f:
        samples = json.load(f)
    
    sample = samples[0]["data"]
    topic = samples[0]["topic"]
    
    # System prompt (v1_basic)
    sys_prompt = """You are a news summarization quality expert. You generate realistic
training data for evaluating summary quality.

You will produce a JSON object with:
1. A news article (200-400 words, CNN/DailyMail style)
2. One high-quality human reference summary (2-3 sentences)
3. Multiple machine-generated summaries of varying quality

Each machine summary gets 4 scores (1.0-5.0):
  coherence | consistency | fluency | relevance

Quality distribution MUST be wide:
  - At least 1 excellent (avg 4.5+)
  - At least 1 mediocre (avg 2.5-3.5)
  - At least 1 poor (avg 1.0-2.0)"""
    
    fig = plt.figure(figsize=(20, 28), facecolor=BG)
    
    # Title
    fig.text(0.5, 0.97, 'SummEval Training Data Generation Pipeline', 
             fontsize=28, fontweight='bold', color=WHITE, ha='center',
             fontfamily='monospace')
    fig.text(0.5, 0.955, 'System Prompt → Qwen3.5-35B → Contrastive Triplets',
             fontsize=14, color=GRAY, ha='center', fontfamily='monospace')
    
    # ---- LEFT COLUMN: System Prompt ----
    ax_sys = fig.add_axes([0.02, 0.58, 0.46, 0.36])
    ax_sys.set_facecolor(CARD_BG)
    ax_sys.set_xlim(0, 1)
    ax_sys.set_ylim(0, 1)
    for spine in ax_sys.spines.values():
        spine.set_color(CYAN)
        spine.set_linewidth(2)
    ax_sys.set_xticks([])
    ax_sys.set_yticks([])
    
    ax_sys.text(0.5, 0.97, '📋 SYSTEM PROMPT (v1_basic)', fontsize=14, fontweight='bold',
               color=CYAN, ha='center', va='top', fontfamily='monospace')
    ax_sys.text(0.03, 0.90, sys_prompt, fontsize=9, color=WHITE, va='top',
               fontfamily='monospace', linespacing=1.4)
    
    # ---- RIGHT COLUMN: Stats ----
    ax_stats = fig.add_axes([0.52, 0.74, 0.46, 0.20])
    ax_stats.set_facecolor(CARD_BG)
    ax_stats.set_xlim(0, 1)
    ax_stats.set_ylim(0, 1)
    for spine in ax_stats.spines.values():
        spine.set_color(GREEN)
        spine.set_linewidth(2)
    ax_stats.set_xticks([])
    ax_stats.set_yticks([])
    
    ax_stats.text(0.5, 0.92, '📊 GENERATION STATS', fontsize=14, fontweight='bold',
                 color=GREEN, ha='center', va='top', fontfamily='monospace')
    
    stats = [
        ('API', 'Qwen3.5-35B-A3B @ qwen-api.jina.ai'),
        ('Speed', '~18s/article, ~56 tok/s'),
        ('Batch', '5/5 valid (100%)'),
        ('Triplets', '23 total (4-5 per article)'),
        ('Articles', '5 unique topics'),
        ('Summaries', '5 per article, quality 1.8-5.0'),
    ]
    for i, (k, v) in enumerate(stats):
        y = 0.78 - i * 0.12
        ax_stats.text(0.05, y, f'{k}:', fontsize=11, color=ORANGE, fontweight='bold',
                     fontfamily='monospace', va='center')
        ax_stats.text(0.30, y, v, fontsize=11, color=WHITE,
                     fontfamily='monospace', va='center')
    
    # ---- RIGHT: Quality Distribution ----
    ax_dist = fig.add_axes([0.52, 0.58, 0.46, 0.14])
    ax_dist.set_facecolor(CARD_BG)
    for spine in ax_dist.spines.values():
        spine.set_color(YELLOW)
        spine.set_linewidth(2)
    
    # Collect all scores from all samples
    all_avgs = []
    for s in samples:
        for ms in s["data"]["machine_summaries"]:
            avg = sum(ms.get(d, 0) for d in ["coherence", "consistency", "fluency", "relevance"]) / 4
            all_avgs.append(avg)
    
    bins = np.arange(1, 5.5, 0.5)
    colors_hist = [RED, RED, ORANGE, ORANGE, BLUE, BLUE, GREEN, GREEN]
    n, _, patches = ax_dist.hist(all_avgs, bins=bins, color=BLUE, edgecolor=BG, linewidth=1.5)
    for patch, c in zip(patches, colors_hist):
        patch.set_facecolor(c)
    ax_dist.set_xlabel('Average Quality Score', color=GRAY, fontsize=10, fontfamily='monospace')
    ax_dist.set_ylabel('Count', color=GRAY, fontsize=10, fontfamily='monospace')
    ax_dist.set_title('Quality Score Distribution (all 25 summaries)', 
                     color=YELLOW, fontsize=12, fontweight='bold', fontfamily='monospace')
    ax_dist.tick_params(colors=GRAY)
    ax_dist.set_facecolor(CARD_BG)
    
    # ---- GENERATED SAMPLE ----
    ax_sample = fig.add_axes([0.02, 0.08, 0.96, 0.48])
    ax_sample.set_facecolor(CARD_BG)
    ax_sample.set_xlim(0, 1)
    ax_sample.set_ylim(0, 1)
    for spine in ax_sample.spines.values():
        spine.set_color(ORANGE)
        spine.set_linewidth(2)
    ax_sample.set_xticks([])
    ax_sample.set_yticks([])
    
    ax_sample.text(0.5, 0.98, f'📰 GENERATED SAMPLE: "{topic}"', fontsize=14, fontweight='bold',
                  color=ORANGE, ha='center', va='top', fontfamily='monospace')
    
    # Article
    article = sample["article"]
    ax_sample.text(0.02, 0.93, 'ARTICLE:', fontsize=11, fontweight='bold', color=CYAN,
                  va='top', fontfamily='monospace')
    wrapped_article = wrap(article[:400] + ('...' if len(article) > 400 else ''), 110)
    ax_sample.text(0.02, 0.90, wrapped_article, fontsize=8.5, color=WHITE, va='top',
                  fontfamily='monospace', linespacing=1.3)
    
    # Human reference
    human_ref = sample["human_summary"]
    ax_sample.text(0.02, 0.74, 'HUMAN REFERENCE:', fontsize=11, fontweight='bold', color=GREEN,
                  va='top', fontfamily='monospace')
    ax_sample.text(0.02, 0.71, wrap(human_ref, 110), fontsize=8.5, color=GREEN, va='top',
                  fontfamily='monospace', linespacing=1.3, alpha=0.9)
    
    # Machine summaries
    ax_sample.text(0.02, 0.63, 'MACHINE SUMMARIES:', fontsize=11, fontweight='bold', color=YELLOW,
                  va='top', fontfamily='monospace')
    
    y = 0.59
    for i, ms in enumerate(sample["machine_summaries"]):
        avg = sum(ms.get(d, 0) for d in ["coherence", "consistency", "fluency", "relevance"]) / 4
        c = score_color(avg)
        
        # Score bar
        dims = f"coh={ms.get('coherence',0):.0f} con={ms.get('consistency',0):.0f} flu={ms.get('fluency',0):.0f} rel={ms.get('relevance',0):.0f}"
        ax_sample.text(0.02, y, f'S{i}', fontsize=10, fontweight='bold', color=c,
                      va='top', fontfamily='monospace')
        
        # Score badge
        badge_width = avg / 5.0 * 0.06
        ax_sample.add_patch(FancyBboxPatch((0.045, y - 0.005), badge_width, 0.018,
                           boxstyle="round,pad=0.003", facecolor=c, alpha=0.3))
        ax_sample.text(0.045, y, f'avg={avg:.1f}', fontsize=9, color=c, va='top',
                      fontfamily='monospace', fontweight='bold')
        ax_sample.text(0.12, y, dims, fontsize=8, color=GRAY, va='top', fontfamily='monospace')
        
        # Summary text
        text = ms["text"][:180] + ('...' if len(ms["text"]) > 180 else '')
        ax_sample.text(0.02, y - 0.025, wrap(text, 115), fontsize=8, color=WHITE, va='top',
                      fontfamily='monospace', linespacing=1.2, alpha=0.85)
        y -= 0.095
    
    # Training triplets arrow
    ax_sample.text(0.02, 0.09, '↓ CONVERTED TO TRAINING TRIPLETS:', fontsize=11, fontweight='bold',
                  color=CYAN, va='top', fontfamily='monospace')
    
    triplet_info = [
        ('article_anchor', 'anchor=article, pos=S0(5.0), neg=S4(1.8)', GREEN),
        ('reference_anchor', 'anchor=human_ref, pos=S0(5.0), neg=S4(1.8)', BLUE),
        ('pairwise', 'anchor=article, pos=S0(5.0), neg=S1(4.0)', ORANGE),
        ('pairwise', 'anchor=article, pos=S3(2.6), neg=S4(1.8)', RED),
    ]
    for j, (ttype, desc, c) in enumerate(triplet_info):
        ax_sample.text(0.04 + j * 0.24, 0.05, f'[{ttype}]', fontsize=8, color=c,
                      fontweight='bold', va='top', fontfamily='monospace')
        ax_sample.text(0.04 + j * 0.24, 0.03, desc, fontsize=7.5, color=GRAY,
                      va='top', fontfamily='monospace')
    
    out = Path(__file__).parent / "output" / "summeval" / "pipeline_viz.png"
    fig.savefig(out, dpi=150, bbox_inches='tight', facecolor=BG)
    print(f"Saved: {out}")
    plt.close()

if __name__ == "__main__":
    draw()
