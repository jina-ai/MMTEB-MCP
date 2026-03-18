# jina-embeddings-v5-text-small: MMTEB Optimization Plan

*Generated 2026-03-13 from live mmteb-api.jina.ai data. Scoring: per-task-type mean (official MTEB leaderboard method).*

---

## 1. Executive Summary

### Current Position

| Benchmark | Rank | Total | Score | Percentile |
|-----------|------|-------|-------|------------|
| MTEB(Multilingual, v2) | **#8** | 163 | 59.87 | 95.7% |
| MTEB(Europe, v1) | **#7** | 161 | 59.17 | 96.3% |
| MTEB(eng, v2) | **#17** | 182 | 65.50 | 91.2% |
| LongEmbed | **#10** | 152 | 66.39 | 94.1% |
| BEIR | **#24** | 209 | 44.69 | 89.0% |

Full task coverage: 41/41 on eng v2, 131/131 on Multilingual v2.

### Target

| Benchmark | Current | Target | Gap to Close |
|-----------|---------|--------|--------------|
| MTEB(eng, v2) | #17 (65.50) | Top 5 (68.40) | +2.90 |
| MTEB(Multilingual, v2) | #8 (59.87) | Top 5 (62.20) | +2.33 |

### Critical Mechanism: Per-Type-Mean Leverage

Overall score = mean of per-type averages. Types with fewer tasks give disproportionate leverage:

| Type (eng v2) | Tasks | Impact per +1pt on ONE task |
|---------------|-------|-----------------------------|
| Summarization | 1 | **0.1429** |
| Reranking | 2 | **0.0714** |
| PairClassification | 3 | **0.0476** |
| Classification | 8 | 0.0179 |
| Clustering | 8 | 0.0179 |
| STS | 9 | 0.0159 |
| Retrieval | 10 | 0.0143 |

Improving SummEval by 1 point = improving ALL 10 retrieval tasks by 1 point each.

---

## 2. Per-Type Gap Analysis

### MTEB(eng, v2) - Gap to Top-5 Average by Type

| Type | Our Avg | Top-5 Avg | Gap | Contribution to Overall Gap |
|------|---------|-----------|-----|----------------------------|
| Retrieval (10 tasks) | 60.07 | 73.37 | 13.30 | **1.90** |
| Clustering (8 tasks) | 54.69 | 66.97 | 12.28 | **1.75** |
| PairClassification (3 tasks) | 84.95 | 91.53 | 6.58 | **0.94** |
| Summarization (1 task) | 31.77 | 37.97 | 6.20 | **0.89** |
| STS (9 tasks) | 87.18 | 90.78 | 3.60 | 0.51 |
| Classification (8 tasks) | 90.42 | 93.20 | 2.78 | 0.40 |
| Reranking (2 tasks) | 49.38 | 52.13 | 2.75 | 0.39 |
| **Total gap to top-5** | | | | **6.78** |

We need +2.90 to reach top 5, so we must close **43%** of the total 6.78 gap.

### MTEB(Multilingual, v2) - Gap to Top-5 Average by Type

| Type | Our Avg | Top-5 Avg | Gap | Contribution to Overall Gap |
|------|---------|-----------|-----|----------------------------|
| BitextMining (13) | 69.71 | 90.84 | 21.13 | **2.11** |
| Retrieval (18) | 64.88 | 77.44 | 12.57 | **1.26** |
| Unknown (3) | 68.38 | 80.49 | 12.11 | **1.21** |
| InstructionReranking (3) | 1.34 | 11.50 | 10.16 | **1.02** |
| Clustering (16) | 53.41 | 61.12 | 7.71 | 0.77 |
| Classification (40) | 71.54 | 77.99 | 6.45 | 0.65 |
| STS (16) | 78.85 | 83.77 | 4.92 | 0.49 |
| PairClassification (11) | 82.93 | 87.36 | 4.43 | 0.44 |
| Reranking (6) | 65.66 | 69.48 | 3.82 | 0.38 |
| MultilabelClassification (5) | 41.97 | 41.28 | -0.69 | -0.07 |
| **Total gap to top-5** | | | | **8.26** |

We need +2.33 to reach top 5 = close **28%** of the 8.26 gap.

---

## 3. Priority Matrix: MTEB(eng, v2)

Tasks ranked by potential impact on overall score if we close the full gap to top-5 average.

| # | Task | Type | Score | Top-5 Avg | Gap | Overall Impact |
|---|------|------|-------|-----------|-----|----------------|
| 1 | SummEvalSummarization.v2 | Summarization (1) | 31.77 | 37.97 | 6.20 | **+0.886** |
| 2 | TwitterSemEval2015 | PairClassification (3) | 72.31 | 85.79 | 13.48 | **+0.642** |
| 3 | TwentyNewsgroupsClustering.v2 | Clustering (8) | 54.34 | 75.59 | 21.25 | +0.380 |
| 4 | StackExchangeClustering.v2 | Clustering (8) | 70.13 | 91.33 | 21.20 | +0.379 |
| 5 | BiorxivClusteringP2P.v2 | Clustering (8) | 47.65 | 67.01 | 19.36 | +0.346 |
| 6 | FiQA2018 | Retrieval (10) | 49.63 | 72.48 | 22.85 | +0.326 |
| 7 | AskUbuntuDupQuestions | Reranking (2) | 66.08 | 70.45 | 4.37 | +0.312 |
| 8 | ArguAna | Retrieval (10) | 65.07 | 86.43 | 21.36 | +0.305 |
| 9 | MedrxivClusteringS2S.v2 | Clustering (8) | 41.43 | 56.48 | 15.05 | +0.269 |
| 10 | MedrxivClusteringP2P.v2 | Clustering (8) | 43.51 | 58.24 | 14.73 | +0.263 |
| 11 | CQADupstackUnixRetrieval | Retrieval (10) | 49.61 | 66.57 | 16.96 | +0.242 |
| 12 | TwitterURLCorpus | PairClassification (3) | 85.99 | 90.72 | 4.73 | +0.225 |
| 13 | TRECCOVID | Retrieval (10) | 78.49 | 93.60 | 15.11 | +0.216 |
| 14 | SCIDOCS | Retrieval (10) | 23.04 | 38.11 | 15.07 | +0.215 |
| 15 | HotpotQAHardNegatives | Retrieval (10) | 69.94 | 84.56 | 14.62 | +0.209 |

**Closing just the top 5 tasks fully = +2.63 pts, nearly enough for top 5.**

Closing the top 10 tasks fully = +4.07 pts, which would put us at 69.57 - rank #1.

---

## 4. Competitive Landscape

### MTEB(eng, v2) Leaderboard Context

| Rank | Model | Score | Gap from Us | Params |
|------|-------|-------|-------------|--------|
| 1 | BOOM_4B_v1 | 69.31 | +3.81 | 4B |
| 2 | QZhou-Embedding | 68.57 | +3.07 | Unknown |
| 3 | Seed1.5-Embedding | 68.53 | +3.03 | Unknown |
| 4 | **Jasper-Token-Compression-600M** | **68.46** | **+2.96** | **600M** |
| 5 | LGAI-Embedding-Preview | 68.40 | +2.90 | Unknown |
| 6 | Qwen3-Embedding-8B | 68.39 | +2.89 | 8B |
| 7 | Seed1.6-embedding | 67.98 | +2.48 | Unknown |
| 8 | Qwen3-Embedding-4B | 67.74 | +2.24 | 4B |
| 9 | gemini-embedding-001 | 67.37 | +1.87 | Unknown |
| 10 | F2LLM-4B | 67.30 | +1.80 | 4B |
| 15 | voyage-3-m-exp | 65.73 | +0.23 | Unknown |
| 16 | F2LLM-1.7B | 65.69 | +0.19 | 1.7B |
| **17** | **jina-v5-text-small** | **65.50** | **---** | **~170M** |
| 21 | jina-v5-text-nano | 65.04 | -0.46 | ~30M |

### Head-to-Head: Jasper-Token-Compression-600M (our #1 comparable-size rival)

Jasper is rank #4 at 600M params - it proves a sub-1B model can reach top 5.

| Category | Jasper | Us | Delta |
|----------|--------|-----|-------|
| Retrieval | ~65.4 avg | 60.07 | **-5.3** |
| Clustering | ~58.7 avg | 54.69 | **-4.0** |
| PairClassification | ~90.15 avg | 84.95 | **-5.2** |
| STS | ~89.0 avg | 87.18 | -1.8 |
| Classification | ~90.1 avg | 90.42 | **+0.3** |
| Summarization | 33.66 | 31.77 | -1.9 |
| Reranking | ~50.6 avg | 49.38 | -1.2 |

Biggest per-task deltas vs Jasper:
- ArguAna: 78.28 vs 65.07 (-13.2)
- TRECCOVID: 89.92 vs 78.49 (-11.4)
- TwitterSemEval2015: 83.20 vs 72.31 (-10.9)
- CQADupstackGaming: 70.85 vs 62.16 (-8.7)
- CQADupstackUnix: 59.13 vs 49.61 (-9.5)
- TwentyNewsgroupsClustering: 67.61 vs 54.34 (-13.3)

Our advantages vs Jasper:
- SICK-R: 91.62 vs 85.30 (+6.3)
- Banking77: 91.46 vs 87.46 (+4.0)
- STSBenchmark: 94.83 vs 92.89 (+1.9)
- Touche2020: 70.59 vs 67.94 (+2.7)

### MTEB(Multilingual, v2) Context

All models above us are 4B+ params. Being #8 as a small model is strong. Key gap: BitextMining (21pt avg gap) and InstructionReranking (10pt gap) - types where scale matters most.

---

## 5. Cross-Benchmark Weakness Correlation

Tasks weak on BOTH eng v2 and Multilingual v2 (genuine model limitations, not benchmark artifacts):

| Task | Eng Percentile | Multi Percentile | Domain |
|------|---------------|-----------------|--------|
| TwitterSemEval2015 | 54.5% | - | Social media |
| BIOSSES | 57.9% | - | Biomedical STS |
| STS17 | 63.0% | 63.0% | Cross-lingual STS |
| TwitterURLCorpus | 64.7% | 64.7% | Social media |
| TRECCOVID | 67.7% | 67.7% | Medical retrieval |
| SCIDOCS | 80.2% | 80.2% | Academic retrieval |
| ArguAna | 83.4% | 83.4% | Argument retrieval |
| StackExchangeClustering.v2 | 84.1% | 84.1% | QA clustering |
| BiorxivClusteringP2P.v2 | 86.7% | 86.7% | Bio clustering |

Multilingual-only weaknesses:
- IsiZuluNewsClassification: **6.7%** percentile (near-total failure)
- AfriSentiClassification: **14.0%** percentile
- SiswatiNewsClassification: **17.1%** percentile
- BibleNLPBitextMining: score 13.56, gap to best = 85.43 (catastrophic)
- InstructionReranking: avg 1.34, top-5 avg 11.50

---

## 6. Task-Specific Strategies for Top 15 Weakest Tasks

### 1. SummEvalSummarization.v2 (Overall Impact: +0.886)

- **Score**: 31.77 | **Rank**: 67/187 | **Percentile**: 64.7%
- **Gap to top-5 avg**: 6.20 | **Best**: LGAI-Embedding-Preview (38.93)
- **Task**: Cosine-spearman between embedding similarity and human summary quality judgments
- **Why we're weak**: Summarization requires salience detection - distinguishing key information from filler. Our model treats all content equally.
- **Training data**: SummEval training pairs, CNN/DailyMail with human ratings, TAC summarization data. Create contrastive pairs where good summaries are near source, bad summaries are far.
- **Gaming vs real**: Medium. Niche metric, but salience detection transfers to retrieval. The leverage is huge because it's the sole Summarization task.
- **Realistic gain**: +3-4 pts (impact: +0.43 to +0.57 on overall)

### 2. TwitterSemEval2015 (Overall Impact: +0.642)

- **Score**: 72.31 | **Rank**: 103/224 | **Percentile**: 54.5% (our WORST)
- **Gap to top-5 avg**: 13.48 | **Best**: voyage-large-2-instruct (89.46)
- **Task**: Paraphrase detection in tweets (max_ap)
- **Why we're weak**: Short, informal text with hashtags, abbreviations, emoji. The model was likely undertrained on social media register.
- **Who succeeds**: Jasper (83.2), Conan-v2 (87.8) - both apparently include social media in training mix
- **Training data**: Twitter paraphrase corpus, PAWS-Twitter, social media NLI, Reddit pairs. Style transfer to augment formal pairs into informal style.
- **Realistic gain**: +6-8 pts (impact: +0.29 to +0.38 on overall)

### 3. TwentyNewsgroupsClustering.v2 (Overall Impact: +0.380)

- **Score**: 54.34 | **Rank**: 30/187 | **Percentile**: 84.5%
- **Gap to top-5 avg**: 21.25 | **Best**: 87.58
- **Task**: Cluster newsgroup posts by topic (20 categories)
- **Why we're weak**: Embeddings optimize for pairwise similarity but not global cluster structure. Topic boundaries are blurry.
- **Training data**: 20Newsgroups train split, Reuters, news categorization. Topic-level contrastive learning with hard negatives from confusable categories.
- **Realistic gain**: +8-12 pts (impact: +0.14 to +0.21 on overall)

### 4. StackExchangeClustering.v2 (Overall Impact: +0.379)

- **Score**: 70.13 | **Rank**: 32/195 | **Percentile**: 84.1%
- **Gap to top-5 avg**: 21.20 | **Best**: gemini (92.07)
- **Why we're weak**: Same clustering limitation. StackExchange has 170+ sub-communities; we fail to distinguish adjacent topics.
- **Training data**: StackExchange tag prediction, question-to-site classification, topic clustering with SE metadata.
- **Realistic gain**: +8-12 pts (impact: +0.14 to +0.21 on overall)

### 5. BiorxivClusteringP2P.v2 (Overall Impact: +0.346)

- **Score**: 47.65 | **Rank**: 27/196 | **Percentile**: 86.7%
- **Gap to top-5 avg**: 19.36 | **Best**: 84.17
- **Why we're weak**: Biomedical domain gap compounded by clustering weakness.
- **Training data**: bioRxiv subject area classification, arXiv categories, MeSH term clustering on PubMed.
- **Realistic gain**: +8-12 pts (impact: +0.14 to +0.21 on overall)

### 6. FiQA2018 (Overall Impact: +0.326)

- **Score**: 49.63 | **Rank**: 51/236 | **Percentile**: 78.8%
- **Gap to top-5 avg**: 22.85 | **Best**: Giga-Embeddings (82.06)
- **Why we're weak**: Financial domain vocabulary and reasoning patterns. Our largest absolute gap in retrieval.
- **Training data**: FiQA train split, FinancialPhraseBank, SEC filing QA, financial news retrieval pairs.
- **Realistic gain**: +10-14 pts (impact: +0.14 to +0.20 on overall)

### 7. AskUbuntuDupQuestions (Overall Impact: +0.312)

- **Score**: 66.08 | **Rank**: 28/211 | **Percentile**: 87.2%
- **Gap to top-5 avg**: 4.37 | **Best**: 75.28
- **Why we're important**: Only 2 Reranking tasks, so each point = 0.0714 overall impact.
- **Training data**: AskUbuntu duplicate pairs, StackExchange duplicate detection data. Small gap, high leverage.
- **Realistic gain**: +2-3 pts (impact: +0.14 to +0.21 on overall)

### 8. ArguAna (Overall Impact: +0.305)

- **Score**: 65.07 | **Rank**: 42/247 | **Percentile**: 83.4%
- **Gap to top-5 avg**: 21.36 | **Best**: 89.79
- **Why we're weak**: Counter-argument retrieval requires understanding argumentative structure, not just topical similarity. We likely retrieve topically similar but non-contrasting documents.
- **Training data**: Args.me, ChangeMyView, debate.org, argument-counterargument pairs.
- **Realistic gain**: +8-12 pts (impact: +0.11 to +0.17 on overall)

### 9-10. MedrxivClustering S2S & P2P (Combined Impact: +0.532)

- **Scores**: 41.43 / 43.51 | **Gaps**: 15.05 / 14.73
- **Why we're weak**: Medical domain gap + clustering weakness (double penalty).
- **Training data**: MeSH term classification on PubMed, medRxiv subject areas, medical topic taxonomy.
- **Realistic gain**: +6-10 pts each (combined impact: +0.21 to +0.36 on overall)

### 11. CQADupstackUnixRetrieval (Impact: +0.242)

- **Score**: 49.61, gap 16.96. Unix/Linux community QA retrieval.
- **Training data**: StackExchange Unix/Linux dump, question-answer pairs.

### 12. TwitterURLCorpus (Impact: +0.225)

- **Score**: 85.99, gap 4.73. Tweet paraphrase via shared URLs.
- **Training data**: Same social media pipeline as TwitterSemEval2015. Combined fix.

### 13. TRECCOVID (Impact: +0.216)

- **Score**: 78.49, gap 15.11. COVID scientific article retrieval.
- **Training data**: CORD-19 dataset with relevance judgments, biomedical query-document pairs.

### 14. SCIDOCS (Impact: +0.215)

- **Score**: 23.04, gap 15.07. Scientific document recommendation.
- **Best model** (Yuan-embedding): 59.86 - nearly 3x our score. Fundamental gap in scientific document understanding.
- **Training data**: S2ORC citation pairs, Semantic Scholar paper-reference data, SPECTER training.

### 15. HotpotQAHardNegatives (Impact: +0.209)

- **Score**: 69.94, gap 14.62. Multi-hop QA retrieval.
- **Best model** (gemini-embedding): 87.01.
- **Training data**: HotpotQA train split, bridge entity pairs, multi-evidence retrieval training.

---

## 7. Training Data Recommendations

### Highest-Priority Data Investments (ranked by overall score impact)

| Priority | Data Need | Key Tasks Helped | Combined Impact | Volume Target |
|----------|-----------|-----------------|-----------------|---------------|
| 1 | Summary quality contrastive pairs | SummEval | +0.43 to +0.57 | 200K pairs |
| 2 | Social media / tweet paraphrase | TwitterSemEval, TwitterURL | +0.40 to +0.55 | 1M pairs |
| 3 | Topic clustering contrastive data (all domains) | All 8 clustering tasks | +0.70 to +1.10 | 5M pairs |
| 4 | Community QA reranking / duplicate detection | AskUbuntu, MindSmall, CQADupstack* | +0.50 to +0.70 | 2M pairs |
| 5 | Financial domain QA/retrieval | FiQA2018 | +0.14 to +0.20 | 500K pairs |
| 6 | Argument mining / counterargument pairs | ArguAna | +0.11 to +0.17 | 200K pairs |
| 7 | Biomedical text pairs (retrieval + STS + clustering) | BIOSSES, TRECCOVID, SCIDOCS, Medrxiv* | +0.50 to +0.70 | 2M pairs |
| 8 | Scientific citation graph pairs | SCIDOCS | +0.10 to +0.15 | 1M pairs |

### Multilingual-Specific Data Priorities

| Priority | Data Need | Impact Area | Notes |
|----------|-----------|-------------|-------|
| 1 | Instruction-following retrieval data | InstructionReranking (+1.02) | FollowIR-style instruction-conditioned retrieval |
| 2 | Low-resource parallel corpora | BitextMining (+2.11) | BibleNLP, Flores language pairs - especially African languages |
| 3 | Hindi/Indic sentiment data | Unknown type (+1.21) | SentimentAnalysisHindi gap = 33.78 |
| 4 | African language text | Classification (+0.65) | IsiZulu, Siswati, Swahili, Afrikaans |
| 5 | Cross-lingual STS pairs | STS (+0.49) | IndicCrosslingualSTS gap = 19.11 |

---

## 8. Architecture Considerations

### 8.1 Inferred Weaknesses

1. **Poor cluster structure**: Consistent 15-21pt gaps on clustering while STS/Classification are strong. The model produces good pairwise similarities but poor global semantic topology. Embeddings are likely anisotropic with poor inter-cluster separation.

2. **No instruction awareness**: InstructionReranking avg = 1.34 (near random). The model ignores retrieval instructions that modify what should be relevant. Jasper and top models support instruction-conditioned retrieval.

3. **Social/informal text gap**: 54.5th percentile on TwitterSemEval2015. Either tokenizer coverage or pretraining corpus skews toward formal text.

4. **Domain coverage holes**: Financial (FiQA gap 22.85), biomedical (TRECCOVID gap 15.11), scientific (SCIDOCS gap 15.07) - all specialized domains where training data was likely sparse.

### 8.2 Recommended Changes

1. **Training objective blend**: Add 10-20% clustering-aware loss (center loss, prototypical networks) alongside contrastive loss. This directly addresses the clustering gap.

2. **Hard negative strategy overhaul**: Current hard negatives likely lack:
   - Topic-confusing negatives (for clustering)
   - Domain-specific negatives (for specialized retrieval)
   - In-batch vs cross-batch negative diversity

   Jasper's superiority across retrieval tasks (+5.3 avg) suggests better negative mining.

3. **Instruction conditioning**: Add instruction prefix capability. Train with task-type instructions: "Retrieve passages that answer this question: {query}" vs "Find documents similar in topic to: {text}". This is necessary for InstructionReranking and would help retrieval generally.

4. **Embedding isotropy**: Apply whitening or normalization strategies to improve cluster separability. The wide clustering gap despite strong STS performance suggests the embedding space is not uniformly utilized.

---

## 9. Benchmark-Gaming vs. Real Improvement

### Genuine improvements (80% of effort)
- Better clustering structure: affects real document organization pipelines
- Financial/medical/scientific domain coverage: genuine gaps affecting real users
- Hard negative mining: directly improves production retrieval quality
- Community QA: StackOverflow/StackExchange search is a massive real use case
- Argument retrieval: useful for research and debate tools

### Primarily benchmark-gaming (be aware)
- **SummEval optimization**: Highest single-task impact (+0.886) only because it's the sole Summarization task. Real-world importance of this specific metric is moderate. But: the underlying skill (salience detection) has genuine value.
- **TwitterSemEval2015**: Dataset from 2015, patterns may be outdated. But: social media text handling is a real need.
- **Instruction Reranking**: FollowIR format is specific; may not generalize to arbitrary instructions.
- **SCIDOCS**: Unusual task formulation (citation prediction as retrieval). Real citation recommendation uses different signals.

### Mixed verdict on priority tasks
| Task | Real Value | Gaming Value | Verdict |
|------|-----------|-------------|---------|
| SummEval | Medium | High (sole type member) | Do it - salience transfers |
| TwitterSemEval | Medium | High (low-count type) | Do it - social text is real need |
| Clustering tasks | High | Medium | Do it - genuine capability gap |
| FiQA | High | Medium | Do it - real domain gap |
| AskUbuntu | High | Medium (low-count type) | Do it - reranking matters |
| SCIDOCS | Low | Medium | Lower priority - unusual metric |
| InstructionReranking | Low | High (multi, low-count) | Only for multi leaderboard |

---

## 10. Roadmap

### Phase 1: High-Leverage Quick Wins

**Target**: +1.5 to +2.0 pts on eng v2 (65.50 -> ~67.0-67.5, rank ~10-12)

| Action | Tasks Improved | Expected Impact | Feasibility |
|--------|---------------|-----------------|-------------|
| Social media paraphrase training data | TwitterSemEval (+8pt), TwitterURLCorpus (+3pt) | +0.52 overall | High |
| Summary quality contrastive training | SummEval (+4pt) | +0.57 overall | High |
| StackExchange/AskUbuntu duplicate pairs | AskUbuntuDupQuestions (+3pt) | +0.21 overall | High |
| Financial QA data | FiQA2018 (+10pt) | +0.14 overall | High |
| **Phase 1 total** | | **+1.44** | |

Phase 1 exploits the per-type-mean leverage: Summarization (1 task), PairClassification (3 tasks), and Reranking (2 tasks) have the highest per-task weights. Small absolute improvements on few tasks = disproportionate overall gains.

### Phase 2: Clustering Overhaul + Domain Coverage

**Target**: +1.0 to +1.5 pts additional (67.5 -> ~68.5-69.0, rank ~5-8)

| Action | Tasks Improved | Expected Impact | Feasibility |
|--------|---------------|-----------------|-------------|
| Clustering-aware training objective | All 8 clustering tasks (+8pt avg) | +0.88 overall | Medium |
| Topic-specific contrastive data (20News, SE, bioRxiv, medRxiv) | 5 clustering tasks | +0.40 overall | Medium |
| Biomedical domain data | TRECCOVID, BIOSSES, Medrxiv* | +0.25 overall | Medium |
| Hard negative mining overhaul | All 10 retrieval tasks (+3pt avg) | +0.43 overall | Medium |
| **Phase 2 total** | | **+1.30** | |

### Phase 3: Fundamental Capabilities

**Target**: +0.5 to +1.0 pts additional (69.0 -> ~69.5-70.0, rank ~2-4)

| Action | Tasks Improved | Expected Impact | Feasibility |
|--------|---------------|-----------------|-------------|
| Argument retrieval training | ArguAna (+12pt) | +0.17 overall | Medium |
| Scientific document training | SCIDOCS (+8pt), HotpotQA (+6pt) | +0.18 overall | Medium-Hard |
| Multi-hop retrieval training | HotpotQA, ClimateFEVER | +0.14 overall | Medium |
| Instruction-aware retrieval | InstructionReranking (multi) | +1.02 on multi only | Hard |
| Low-resource language data | BitextMining, African/Indic classification | +2.11 on multi only | Hard |
| **Phase 3 total** | | **+0.49 eng, +3.13 multi** | |

---

## 11. Expected Impact Summary

### MTEB(eng, v2) Projection

| Phase | Score | Rank (est.) | Delta |
|-------|-------|-------------|-------|
| Current | 65.50 | #17 | - |
| After Phase 1 | ~66.9 | #11-13 | +1.4 |
| After Phase 2 | ~68.2 | #5-8 | +2.7 |
| After Phase 3 | ~68.7 | #3-6 | +3.2 |

### MTEB(Multilingual, v2) Projection

| Phase | Score | Rank (est.) | Delta |
|-------|-------|-------------|-------|
| Current | 59.87 | #8 | - |
| After Phase 1 | ~60.5 | #7 | +0.6 |
| After Phase 2 | ~61.3 | #6-7 | +1.4 |
| After Phase 3 | ~62.5 | #5 | +2.6 |

### Score Targets vs. Competition

| Milestone | Score Needed | What It Takes |
|-----------|-------------|---------------|
| Pass F2LLM-1.7B (#16) | 65.70 | Social media data alone |
| Pass voyage-3-m-exp (#15) | 65.74 | Phase 1 partial |
| Pass gemini-001 (#9) | 67.37 | Phase 1 + Phase 2 partial |
| Pass Qwen3-4B (#8) | 67.74 | Phase 2 complete |
| Pass Jasper-600M (#4) | 68.46 | Phase 2 + Phase 3 partial |
| Top 1 | 69.31 | Full Phase 3 + some luck |

### Key Risks

1. **Regression**: Improving weak tasks may degrade strong ones (STS, Classification). Must use replay buffers and monitor all tasks.
2. **Ceiling effects**: Some gaps (ArguAna, SCIDOCS) may be partly architectural - the task formulation may favor architectures we can't match without fundamental changes.
3. **Leaderboard dynamics**: Other models are improving too. These projections assume current competition is static.
4. **Per-type-mean fragility**: Heavy investment in low-count types (Summarization, Reranking) is efficient but fragile - if MTEB adds tasks to these types, the leverage drops.
5. **Evaluation variance**: SummEval and BIOSSES have small test sets with high score variance. A 2-3pt swing could be noise.

---

## 12. Appendix: Complete Task Data

### MTEB(eng, v2) - All 41 Tasks (sorted by percentile)

| Task | Type | Score | Rank/Total | Percentile | Gap to Best |
|------|------|-------|-----------|------------|-------------|
| TwitterSemEval2015 | PairClassification | 72.31 | 103/224 | 54.5% | 17.15 |
| BIOSSES | STS | 85.16 | 97/228 | 57.9% | 11.76 |
| STS17 | STS | 87.18 | 89/238 | 63.0% | 6.24 |
| TwitterURLCorpus | PairClassification | 85.99 | 83/232 | 64.7% | 9.72 |
| SummEvalSummarization.v2 | Summarization | 31.77 | 67/187 | 64.7% | 7.16 |
| TRECCOVID | Retrieval | 78.49 | 82/251 | 67.7% | 19.84 |
| HotpotQAHardNegatives | Retrieval | 69.94 | 46/187 | 75.9% | 17.07 |
| CQADupstackGamingRetrieval | Retrieval | 62.16 | 51/232 | 78.4% | 19.45 |
| FiQA2018 | Retrieval | 49.63 | 51/236 | 78.8% | 32.43 |
| SCIDOCS | Retrieval | 23.04 | 50/247 | 80.2% | 36.82 |
| SprintDuplicateQuestions | PairClassification | 96.56 | 44/234 | 81.6% | 1.82 |
| TweetSentimentExtractionClassification | Classification | 72.07 | 39/226 | 83.2% | 16.16 |
| ArguAna | Retrieval | 65.07 | 42/247 | 83.4% | 24.72 |
| StackExchangeClustering.v2 | Clustering | 70.13 | 32/195 | 84.1% | 21.94 |
| TwentyNewsgroupsClustering.v2 | Clustering | 54.34 | 30/187 | 84.5% | 33.24 |
| STS13 | STS | 88.70 | 36/236 | 85.2% | 9.06 |
| ImdbClassification | Classification | 95.55 | 33/227 | 85.9% | 1.82 |
| BiorxivClusteringP2P.v2 | Clustering | 47.65 | 27/196 | 86.7% | 36.52 |
| CQADupstackUnixRetrieval | Retrieval | 49.61 | 31/231 | 87.0% | 22.37 |
| MedrxivClusteringP2P.v2 | Clustering | 43.51 | 27/201 | 87.1% | 28.48 |
| AskUbuntuDupQuestions | Reranking | 66.08 | 28/211 | 87.2% | 9.20 |
| MedrxivClusteringS2S.v2 | Clustering | 41.43 | 24/195 | 88.2% | 28.80 |
| ArXivHierarchicalClusteringS2S | Clustering | 62.71 | 24/197 | 88.3% | 2.77 |
| MindSmallReranking | Reranking | 32.69 | 23/207 | 89.4% | 1.68 |
| STS22.v2 | STS | 70.97 | 21/189 | 89.4% | 6.21 |
| FEVERHardNegatives | Retrieval | 90.46 | 16/186 | 91.9% | 4.07 |
| ClimateFEVERHardNegatives | Retrieval | 41.75 | 15/186 | 92.5% | 17.30 |
| StackExchangeClusteringP2P.v2 | Clustering | 51.95 | 14/186 | 93.0% | 3.15 |
| STS14 | STS | 88.50 | 12/236 | 95.3% | 9.03 |
| ArXivHierarchicalClusteringP2P | Clustering | 65.79 | 9/196 | 95.9% | 2.90 |
| Banking77Classification | Classification | 91.46 | 10/229 | 96.1% | 2.81 |
| STS12 | STS | 85.11 | 9/236 | 96.6% | 10.35 |
| MTOPDomainClassification | Classification | 98.93 | 9/251 | 96.8% | 1.02 |
| STS15 | STS | 92.58 | 8/236 | 97.0% | 5.53 |
| AmazonCounterfactualClassification | Classification | 94.29 | 8/265 | 97.4% | 2.67 |
| MassiveIntentClassification | Classification | 85.32 | 8/315 | 97.8% | 6.62 |
| ToxicConversationsClassification | Classification | 93.67 | 5/234 | 98.3% | 3.92 |
| MassiveScenarioClassification | Classification | 92.05 | 5/311 | 98.7% | 7.25 |
| Touche2020Retrieval.v3 | Retrieval | 70.59 | 3/177 | 98.9% | 4.06 |
| SICK-R | STS | 91.62 | 3/235 | 99.1% | 3.03 |
| STSBenchmark | STS | 94.83 | 2/237 | 99.6% | 0.21 |
