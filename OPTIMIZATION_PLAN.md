# jina-embeddings-v5-text-small: MMTEB Optimization Plan

## 1. Executive Summary

### Current Position
- **MTEB(eng, v2)**: Rank 57/344 (83.7th percentile), average score 71.50
- **MTEB(Multilingual, v2)**: Rank 105/381 (72.7th percentile), average score 67.00
- **41/41 tasks evaluated** on eng v2 (full coverage)
- **131/131 tasks evaluated** on multilingual v2 (full coverage)

### Key Strengths
- Classification: 93.23 avg (top-5 on several tasks: MTOPDomain 98.93, MassiveScenario 92.05)
- STS: 87.18 avg (STSBenchmark 94.83 rank #2, SICK-R 91.62 rank #3)
- Strong per-language results: cmn rank 5, pol rank 9, deu rank 13, kor rank 8

### Key Weaknesses
- Retrieval: 56.94 avg (gap of 22.81 to #1 per task, 15.13 to top-5 avg)
- Clustering: 54.69 avg (gap of 19.73 to #1, 12.28 to top-5 avg)
- PairClassification: 84.95 avg (dragged down by Twitter tasks)
- Summarization: 31.77 (single task, rank 67/187)

### Target Position
- **Phase 1 target**: Rank ~40 (top 12%), score ~73.5 (+2.0)
- **Phase 2 target**: Rank ~25 (top 7%), score ~75.5 (+4.0)
- **Phase 3 target**: Rank ~15 (top 4%), score ~77.0+ (+5.5)

### Competitive Context
The top models are mostly 7B+ parameter LLM-based embeddings:
| Rank | Model | Score | Notes |
|------|-------|-------|-------|
| 1 | ai-forever/FRIDA | 84.11 | Russian-origin, full eval |
| 2 | TencentBAC/Conan-embedding-v1 | 82.17 | Large model |
| 3 | sensenova/piccolo-large-zh-v2 | 81.67 | Chinese-origin |
| 7 | BAAI/bge-en-icl | 80.57 | 7B params, ICL |
| 25 | jxm/cde-small-v2 | 74.86 | Small model, beats us by 3.36 |
| 28 | infgrad/Jasper-Token-Compression-600M | 74.75 | 600M params, beats us by 3.25 |
| 57 | **jina-embeddings-v5-text-small** | **71.50** | Our model |
| 67 | jina-embeddings-v5-text-nano | 70.84 | Our nano variant |
| 69 | jina-embeddings-v4 | 70.10 | Previous generation |

Critical insight: **Jasper-Token-Compression-600M (rank 28, score 74.75)** is a similar-size model that beats us by 3.25 points across nearly every task category. This is our most actionable competitive benchmark.

---

## 2. Task-Type Gap Analysis

### Retrieval (7 tasks) - CRITICAL GAP
- **Our avg**: 56.94 | **Top-5 avg**: 72.07 | **Gap**: 15.13
- **Weight in overall score**: 7/41 = 17.1% of benchmark
- **Potential score impact**: Closing half the gap to top-5 = +1.29 points overall

| Task | Our Score | Top-5 Avg | Gap | Rank | Domain |
|------|-----------|-----------|-----|------|--------|
| SCIDOCS | 23.04 | 38.11 | 15.07 | 50/247 | Academic/Scientific |
| FiQA2018 | 49.63 | 72.48 | 22.85 | 51/236 | Financial |
| CQADupstackUnixRetrieval | 49.61 | 66.57 | 16.96 | 31/231 | Community QA |
| CQADupstackGamingRetrieval | 62.16 | 76.06 | 13.90 | 51/232 | Community QA |
| ArguAna | 65.07 | 86.43 | 21.36 | 42/247 | Argumentation |
| TRECCOVID | 78.49 | 93.60 | 15.11 | 82/251 | Medical/COVID |
| Touche2020Retrieval.v3 | 70.59 | 71.23 | 0.64 | 3/177 | Argumentation |

**Pattern**: Massive gaps on domain-specific retrieval (financial, scientific, community QA). The model struggles most with specialized vocabulary and domain-specific relevance patterns.

**Jasper-600M comparison on retrieval**:
- SCIDOCS: 25.51 vs our 23.04 (+2.47)
- FiQA2018: 53.89 vs our 49.63 (+4.26)
- CQADupstackGaming: 70.85 vs our 62.16 (+8.69)
- CQADupstackUnix: 59.13 vs our 49.61 (+9.52)
- TRECCOVID: 89.92 vs our 78.49 (+11.43)
- ArguAna: 78.28 vs our 65.07 (+13.21)

### Clustering (8 tasks) - MAJOR GAP
- **Our avg**: 54.69 | **Top-5 avg**: 66.97 | **Gap**: 12.28
- **Weight in overall score**: 8/41 = 19.5% of benchmark
- **Potential score impact**: Closing half the gap to top-5 = +1.20 points overall

| Task | Our Score | Top-5 Avg | Gap | Domain |
|------|-----------|-----------|-----|--------|
| MedrxivClusteringS2S.v2 | 41.43 | 56.48 | 15.05 | Biomedical |
| MedrxivClusteringP2P.v2 | 43.51 | 58.24 | 14.73 | Biomedical |
| BiorxivClusteringP2P.v2 | 47.65 | 67.01 | 19.36 | Biomedical |
| StackExchangeClustering.v2 | 70.13 | 91.33 | 21.20 | Community QA |
| TwentyNewsgroupsClustering.v2 | 54.34 | 75.59 | 21.25 | News |
| StackExchangeClusteringP2P.v2 | 51.95 | 54.56 | 2.61 | Community QA |
| ArXivHierarchicalClusteringS2S | 62.71 | 65.11 | 2.40 | Academic |
| ArXivHierarchicalClusteringP2P | 65.79 | 67.44 | 1.65 | Academic |

**Pattern**: Biomedical clustering is catastrophically weak (40s range). StackExchange and newsgroup clustering also have large gaps. The model cannot distinguish fine-grained topical differences in specialized domains.

**Jasper-600M comparison on clustering**:
- TwentyNewsgroupsClustering: 67.61 vs our 54.34 (+13.27)
- StackExchangeClustering: 77.23 vs our 70.13 (+7.10)
- BiorxivClusteringP2P: 51.96 vs our 47.65 (+4.31)
- MedrxivClusteringS2S: 46.23 vs our 41.43 (+4.80)

### PairClassification (3 tasks) - MODERATE GAP
- **Our avg**: 84.95 | **Top-5 avg**: 91.53 | **Gap**: 6.58
- **Weight**: 3/41 = 7.3%
- **Potential score impact**: Closing half gap = +0.24 points

| Task | Our Score | Top-5 Avg | Gap | Domain |
|------|-----------|-----------|-----|--------|
| TwitterSemEval2015 | 72.31 | 85.79 | 13.48 | Social/Twitter |
| TwitterURLCorpus | 85.99 | 90.72 | 4.73 | Social/Twitter |
| SprintDuplicateQuestions | 96.56 | 98.08 | 1.52 | Telecom |

**Pattern**: Both weak tasks are Twitter data. The model underperforms heavily on informal, social media text with hashtags, mentions, and abbreviations. Rank 103/224 on TwitterSemEval is our worst percentile (54.5%) across all tasks.

### STS (9 tasks) - MODERATE GAP
- **Our avg**: 87.18 | **Top-5 avg**: 90.78 | **Gap**: 3.60
- **Weight**: 9/41 = 22.0%
- **Potential score impact**: Closing half gap = +0.40 points

The STS gap is mostly driven by BIOSSES (biomedical, gap 7.04) and STS13/STS17 (gaps 6.51 and 5.62). STSBenchmark and SICK-R are already near top (rank 2 and 3).

### Reranking (2 tasks) - SMALL GAP
- **Our avg**: 49.38 | **Top-5 avg**: 52.13 | **Gap**: 2.75
- **Weight**: 2/41 = 4.9%
- Limited impact but AskUbuntuDupQuestions (gap 4.37) is addressable.

### Classification (5 tasks) - SMALL GAP
- **Our avg**: 93.23 | **Top-5 avg**: 95.00 | **Gap**: 1.78
- Already strong. MassiveIntentClassification (gap 3.09) is the main opportunity.

### Summarization (1 task) - MODERATE GAP
- **Score**: 31.77 | **Top-5 avg**: 37.97 | **Gap**: 6.20
- **Weight**: 1/41 = 2.4%
- Limited weight but potential for easy improvement.

---

## 3. Priority Matrix

Tasks ranked by (contribution to overall score improvement) x (feasibility):

### Tier 1: High Impact, High Feasibility
These tasks have large gaps AND the improvements are achievable with training data augmentation.

| Priority | Task | Type | Gap to Top-5 | Weight (1/41) | Score Impact | Feasibility |
|----------|------|------|---------------|---------------|--------------|-------------|
| 1 | StackExchangeClustering.v2 | Clustering | 21.20 | 2.44% | 0.52 | HIGH - abundant StackExchange data |
| 2 | TwentyNewsgroupsClustering.v2 | Clustering | 21.25 | 2.44% | 0.52 | HIGH - classic dataset, augmentable |
| 3 | FiQA2018 | Retrieval | 22.85 | 2.44% | 0.56 | HIGH - financial QA pairs available |
| 4 | CQADupstackGamingRetrieval | Retrieval | 13.90 | 2.44% | 0.34 | HIGH - StackExchange data |
| 5 | CQADupstackUnixRetrieval | Retrieval | 16.96 | 2.44% | 0.41 | HIGH - StackExchange data |
| 6 | ArguAna | Retrieval | 21.36 | 2.44% | 0.52 | MEDIUM - argument mining data |
| 7 | TwitterSemEval2015 | PairClass | 13.48 | 2.44% | 0.33 | MEDIUM - Twitter NLI data |
| 8 | BiorxivClusteringP2P.v2 | Clustering | 19.36 | 2.44% | 0.47 | MEDIUM - biomedical data needed |

### Tier 2: High Impact, Medium Feasibility

| Priority | Task | Type | Gap to Top-5 | Weight (1/41) | Score Impact | Feasibility |
|----------|------|------|---------------|---------------|--------------|-------------|
| 9 | TRECCOVID | Retrieval | 15.11 | 2.44% | 0.37 | MEDIUM - COVID literature |
| 10 | MedrxivClusteringP2P.v2 | Clustering | 14.73 | 2.44% | 0.36 | MEDIUM - biomedical |
| 11 | MedrxivClusteringS2S.v2 | Clustering | 15.05 | 2.44% | 0.37 | MEDIUM - biomedical |
| 12 | HotpotQAHardNegatives | Unknown/Retr | 14.62 | 2.44% | 0.36 | MEDIUM - multi-hop QA |
| 13 | SCIDOCS | Retrieval | 15.07 | 2.44% | 0.37 | MEDIUM - scientific docs |
| 14 | TweetSentimentExtraction | Unknown/Class | 10.05 | 2.44% | 0.25 | MEDIUM - Twitter data |
| 15 | ClimateFEVERHardNegatives | Unknown/Retr | 8.96 | 2.44% | 0.22 | MEDIUM - fact verification |

### Tier 3: Lower Impact or Lower Feasibility

| Task | Type | Gap to Top-5 | Score Impact |
|------|------|--------------|--------------|
| BIOSSES | STS | 7.04 | 0.17 |
| STS13 | STS | 6.51 | 0.16 |
| SummEvalSummarization.v2 | Summarization | 6.20 | 0.15 |
| STS17 | STS | 5.62 | 0.14 |
| TwitterURLCorpus | PairClass | 4.73 | 0.12 |
| AskUbuntuDupQuestions | Reranking | 4.37 | 0.11 |

**Total potential improvement if we close half the gap to top-5 on all tasks: ~5.0 points (71.50 -> 76.50)**

---

## 4. Competitive Landscape Analysis

### Who Beats Us and Why

**infgrad/Jasper-Token-Compression-600M (rank 28, 74.75)**
- Similar parameter count (~600M vs our small model)
- Beats us on 38/41 tasks where both have scores
- Largest advantages: ArguAna +13.21, TRECCOVID +11.43, CQADupstackGaming +8.69
- Their secret: likely heavy hard-negative mining and token compression for efficiency
- Key takeaway: **a model our size CAN score 74.75** - our architecture is not the bottleneck

**jxm/cde-small-v2 (rank 25, 74.86)**
- Small model, beats us by 3.36 on partial eval
- Strong on retrieval: ArguAna 74.96 vs our 65.07, TRECCOVID 80.55 vs our 78.49
- Contextual Document Embeddings approach - document-aware representations
- Key takeaway: novel representation approaches can help at small scale

**BAAI/bge-en-icl (rank 7, 80.57)**
- 7B param LLM-based, with in-context learning
- On shared tasks: ArguAna 83.08 (vs our 65.07), FiQA 59.67 (vs 49.63)
- Twitter tasks: 79.34 (vs 72.31), 87.86 (vs 85.99)
- Key takeaway: LLM backbone gives broad coverage; ICL gives task adaptation

**Top models (FRIDA 84.11, Conan 82.17)**
- Likely 7B+ parameters
- Only evaluated on subset of tasks (2 tasks for FRIDA on eng v2)
- Their high averages partly reflect selective evaluation on strong tasks
- Key takeaway: partial evaluation inflates apparent performance

### Similar-Size Models That Beat Us

From the top 100 rankings, models roughly in our parameter range (sub-1B) that outperform:
1. jxm/cde-small-v2 (74.86) - contextual doc embeddings
2. infgrad/Jasper-Token-Compression-600M (74.75) - token compression
3. Alibaba-NLP/gte-modernbert-base (73.43) - ModernBERT backbone
4. llmrails/ember-v1 (73.13)
5. Alibaba-NLP/gte-base-en-v1.5 (72.87)

---

## 5. Cross-Benchmark Patterns

### Systematic Weaknesses (consistent across eng v2 and Multilingual v2)

**1. Biomedical/Scientific Domain**
- BIOSSES: rank 97/228 (STS, biomedical)
- TRECCOVID: rank 82/251 (Retrieval, COVID medical)
- BiorxivClusteringP2P: rank 27/196 (better but gap 19.36)
- MedrxivClusteringP2P: rank 27/201 (gap 14.73)
- MedrxivClusteringS2S: rank 24/195 (gap 15.05)
- SCIDOCS: rank 50/247 (academic/scientific retrieval)
- MTEB(Medical, v1): rank 113/307 (63.5th percentile) - worst single-domain benchmark

**Diagnosis**: The model has insufficient exposure to biomedical and scientific text. PubMed, bioRxiv, medRxiv abstracts, and clinical text are underrepresented in training.

**2. Social Media / Informal Text**
- TwitterSemEval2015: rank 103/224 (54.5th percentile - worst task)
- TwitterURLCorpus: rank 83/232 (64.7th percentile)
- TweetSentimentExtraction: rank 39/226 (better)
- Multilingual: MacedonianTweetSentiment, BrazilianToxicTweets also weak

**Diagnosis**: Twitter/social media text with hashtags, @mentions, informal language, abbreviations is poorly represented. The tokenizer and training data likely skew toward formal text.

**3. Community QA / Forum Text**
- CQADupstackGamingRetrieval: rank 51/232
- CQADupstackUnixRetrieval: rank 31/231
- StackExchangeClustering.v2: rank 32/195
- AskUbuntuDupQuestions: rank 28/211

**Diagnosis**: Forum-style text with code snippets, technical jargon, and question-answer formatting is an identifiable weakness.

**4. Financial Domain**
- FiQA2018: rank 51/236 (gap 22.85 to top-5)
- FinancialPhrasebankClassification (multilingual): rank 133/164 (19.5th percentile - catastrophic)

**Diagnosis**: Financial text is severely underrepresented. This includes both financial news and financial QA.

**5. Bitext Mining (Multilingual-specific)**
- BibleNLPBitextMining: 13.56 (gap to best: 85.43)
- NollySentiBitextMining: 38.82 (gap: 42.01)
- FloresBitextMining: 57.99 (gap: 41.81)
- Tatoeba: 61.13 (gap: 32.49)

**Diagnosis**: Cross-lingual alignment, especially for low-resource languages, is weak. This is expected for a text-focused model but represents a major multilingual gap.

**6. Low-Resource African/South Asian Languages**
- IsiZuluNewsClassification: rank 154/164 (6.7th percentile)
- AfriSentiClassification: rank 142/164 (14.0th percentile)
- SiswatiNewsClassification: rank 137/164 (17.1th percentile)
- SinhalaNewsClassification: rank 54/163

**Diagnosis**: These languages likely have zero or near-zero representation in training data.

---

## 6. Training Data Recommendations

### Retrieval Training Data (Highest Priority)

**A. Hard Negative Mining Overhaul**
The single most impactful change. Our retrieval scores suggest weak hard negatives during contrastive training.
- Current gap to Jasper-600M on retrieval: 8-13 points per task
- Implement BM25 hard negatives + cross-encoder reranked negatives
- Mine negatives from the same domain as each query (in-domain negatives are harder)
- Target: 10M+ hard negative pairs across domains

**B. Domain-Specific Retrieval Pairs**

| Domain | Target Tasks | Data Sources | Volume Target |
|--------|-------------|--------------|---------------|
| Financial | FiQA2018 | FiQA dataset, SEC filings QA, financial news QA, Bloomberg QA pairs | 500K pairs |
| Scientific | SCIDOCS | S2ORC citation pairs, paper-abstract pairs, SPECTER training data | 1M pairs |
| Medical/COVID | TRECCOVID, BIOSSES | PubMed QA, BioASQ, CORD-19 query-doc pairs, MedQA | 500K pairs |
| Community QA | CQADupstack* | Full StackExchange dump (all 170+ sites), title-body pairs, duplicate question pairs | 2M pairs |
| Argumentation | ArguAna | Args.me corpus, debate.org data, argument-counterargument pairs | 200K pairs |
| Multi-hop | HotpotQA | HotpotQA full train set, Natural Questions, TriviaQA multi-evidence | 500K pairs |

### Clustering Training Data

Clustering performance correlates with the model's ability to produce well-separated embeddings for different topics.

**A. Topic Classification Pre-training**
- Train on large-scale topic classification: Wikipedia section headers, Reddit subreddit classification, arXiv categories
- 20Newsgroups-style data: RSS feed aggregation, news article categorization
- Biomedical: MeSH heading classification on PubMed abstracts

**B. Contrastive Clustering Objective**
- Add a clustering-aware training objective where documents from the same cluster should be closer
- Use datasets: 20Newsgroups, Reuters, StackExchange tags, arXiv categories
- This directly addresses our 12+ point clustering gap

### PairClassification / Social Media Data

**A. Twitter/Social Media Corpus**
- Twitter paraphrase pairs from PAWS-Twitter
- Social media NLI: SNLI/MultiNLI augmented with informal text style
- Reddit comment pairs (agreement/disagreement)
- Target: 1M social media text pairs

**B. Informal Text Augmentation**
- Apply text style transfer to convert formal training pairs to informal style
- Add hashtag, mention, emoji context
- Include URL-sharing patterns (for TwitterURLCorpus)

### Multilingual Data Gaps

**A. Low-Resource Language Coverage**
- IsiZulu, Siswati: South African language corpora (NCHLT, SADiLaR)
- Sinhala: Sinhala Wikipedia, news corpora
- African sentiment: AfriSenti training data directly

**B. Bitext Mining**
- Parallel corpora: OPUS, CCAligned, WikiMatrix for language pairs where we're weak
- Focus on: Yoruba, Hausa, Swahili, Indonesian pairs
- Bible translations (for BibleNLPBitextMining)

---

## 7. Architecture Considerations

### 7.1 Hard Negative Mining Pipeline
Not architectural per se, but the most impactful infrastructure change:
- Implement a multi-stage hard negative mining pipeline
- Stage 1: BM25 retrieval for initial hard negatives
- Stage 2: Current model inference for semi-hard negatives
- Stage 3: Cross-encoder scoring for difficulty calibration
- This is likely what separates Jasper-600M and cde-small-v2 from us

### 7.2 Matryoshka Representation Learning (MRL)
If not already implemented:
- Train with MRL to improve performance at multiple dimension levels
- Several top models (Conan, Jasper) use this technique
- Can improve clustering and retrieval at all granularities

### 7.3 Instruction-Tuning
The gap between our model and instruction-tuned models (bge-en-icl, SFR-Embedding-Mistral) on retrieval and clustering suggests:
- Add task-type-specific instruction prefixes during training
- "Retrieve relevant passages for: {query}" vs "Classify the topic of: {text}"
- This helps the model produce task-appropriate representations

### 7.4 Late Interaction / Token-Level Features
For retrieval tasks specifically, consider:
- Hybrid scoring with token-level interactions (ColBERT-style) for hard tasks
- This could close the retrieval gap without increasing model size

### 7.5 Longer Context Handling
- LongEmbed rank 22/170 (87.6th percentile) - decent but improvable
- Ensure chunking/pooling strategies handle long documents in clustering tasks (biomedical abstracts can be 300+ tokens)

---

## 8. Task-Specific Strategies (Top 15 Weakest)

### 1. TwitterSemEval2015 (Rank 103/224, Score 72.31, Percentile 54.5%)
- **Type**: PairClassification (tweet paraphrase detection)
- **Domain**: Social, informal English
- **Gap to top-5**: 13.48
- **Who beats us**: voyage-large-2-instruct (89.46), Conan-v2 (87.83), Jasper (83.20)
- **Strategy**: Add Twitter paraphrase corpus to training. Include SemEval 2015 Task 1 training split (not test). Augment with informal text style transfer. The model likely struggles with tweet-specific features (RT, @, #, URL shorteners).
- **Expected gain**: +5-8 points with targeted Twitter data

### 2. BIOSSES (Rank 97/228, Score 85.16, Percentile 57.9%)
- **Type**: STS (biomedical sentence similarity)
- **Domain**: Medical
- **Gap to top-5**: 7.04
- **Who beats us**: STS-multilingual-mpnet (96.92), QZhou (93.03), Jasper (91.68)
- **Strategy**: Add PubMed sentence pair data. Include BIOSSES training split. Add BioSentVec training data. Our jina-v4 already scores 89.21 here - investigate what v4 does differently for biomedical.
- **Expected gain**: +4-6 points

### 3. STS17 (Rank 89/238, Score 87.18, Percentile 63.0%)
- **Type**: STS (multilingual semantic similarity)
- **Domain**: News, Web
- **Gap to top-5**: 5.62
- **Who beats us**: Jasper (93.42), Seed1.5 (93.23), Linq-Embed-Mistral (92.68)
- **Strategy**: STS17 includes cross-lingual pairs (en-de, en-ar, etc.). Improve cross-lingual alignment with parallel sentence pairs. Add STS training data from SemEval 2017.
- **Expected gain**: +3-4 points

### 4. TwitterURLCorpus (Rank 83/232, Score 85.99, Percentile 64.7%)
- **Type**: PairClassification (tweet URL paraphrase)
- **Domain**: Social
- **Gap to top-5**: 4.73
- **Strategy**: Same Twitter data augmentation as #1. This task specifically involves URL-sharing tweets. Include URL context in training pairs.
- **Expected gain**: +2-3 points

### 5. SummEvalSummarization.v2 (Rank 67/187, Score 31.77, Percentile 64.7%)
- **Type**: Summarization (news summary quality)
- **Domain**: News
- **Gap to top-5**: 6.20
- **Strategy**: Add document-summary pairs from CNN/DailyMail, XSum, and news summarization datasets. The task measures correlation between embedding similarity and human-judged summary quality. Add contrastive pairs of good vs bad summaries.
- **Expected gain**: +3-5 points (high variance on this task)

### 6. TRECCOVID (Rank 82/251, Score 78.49, Percentile 67.7%)
- **Type**: Retrieval (COVID scientific articles)
- **Domain**: Medical, Academic
- **Gap to top-5**: 15.11
- **Who beats us**: Yuan-embedding (98.33), Qwen3 (94.99), Octen-8B (91.25)
- **Strategy**: Add CORD-19 query-document pairs. Include COVID-specific terminology in training. The massive gap (20 points to #1) suggests the model doesn't understand medical query intent well. Hard negative mining from CORD-19 corpus.
- **Expected gain**: +5-8 points

### 7. HotpotQAHardNegatives (Rank 46/187, Score 69.94, Percentile 75.9%)
- **Type**: Multi-hop retrieval
- **Gap to top-5**: 14.62
- **Who beats us**: gemini-embedding (87.01), Seed1.5 (86.07), NV-Embed-v2 (83.83)
- **Strategy**: Multi-hop reasoning requires understanding complex queries that reference multiple entities. Add HotpotQA training data with bridge entity pairs. Train with compositional query understanding.
- **Expected gain**: +4-6 points

### 8. CQADupstackGamingRetrieval (Rank 51/232, Score 62.16, Percentile 78.4%)
- **Type**: Retrieval (gaming forum QA)
- **Domain**: Community QA, Web
- **Gap to top-5**: 13.90
- **Who beats us**: Yuan-embedding (81.61), voyage-3-m-exp (78.61), Jasper (70.85)
- **Strategy**: Add StackExchange Gaming dump to training. Include question-answer, question-duplicate, and title-body pairs. Gaming-specific vocabulary and context.
- **Expected gain**: +5-8 points

### 9. FiQA2018 (Rank 51/236, Score 49.63, Percentile 78.8%)
- **Type**: Retrieval (financial QA)
- **Domain**: Financial
- **Gap to top-5**: 22.85 (one of our largest gaps)
- **Who beats us**: Giga-Embeddings (82.06), voyage-3-m-exp (78.01), Conan-v2 (71.86)
- **Strategy**: Financial domain data is critical. Add: FiQA training split, FinancialPhraseBank pairs, SEC filing QA, financial news-query pairs. The 32-point gap to #1 suggests fundamental domain gap.
- **Expected gain**: +8-12 points

### 10. SCIDOCS (Rank 50/247, Score 23.04, Percentile 80.2%)
- **Type**: Retrieval (scientific document recommendation)
- **Domain**: Academic, Scientific
- **Gap to top-5**: 15.07
- **Who beats us**: Yuan-embedding (59.86), voyage-3-m-exp (34.53), Qwen3 (32.74)
- **Strategy**: Citation graph data, paper-reference pairs from S2ORC. SCIDOCS evaluates multiple subtasks including co-citation and co-read prediction. Need scientific document understanding training data.
- **Expected gain**: +4-6 points

### 11. StackExchangeClustering.v2 (Rank 32/195, Score 70.13, Gap to Top-5 21.20)
- **Strategy**: StackExchange topic classification data across all 170+ sites. Tag prediction as auxiliary clustering task.
- **Expected gain**: +6-10 points

### 12. TwentyNewsgroupsClustering.v2 (Rank 30/187, Score 54.34, Gap to Top-5 21.25)
- **Strategy**: Newsgroup topic classification training. 20-class text classification with contrastive learning. Include similar news categorization datasets.
- **Expected gain**: +6-10 points

### 13. BiorxivClusteringP2P.v2 (Rank 27/196, Score 47.65, Gap to Top-5 19.36)
- **Strategy**: arXiv category classification, bioRxiv subject area classification. MeSH term clustering on PubMed.
- **Expected gain**: +5-8 points

### 14. MedrxivClusteringS2S.v2 (Rank 24/195, Score 41.43, Gap to Top-5 15.05)
- **Strategy**: Same as #13 but focused on medRxiv medical subject areas.
- **Expected gain**: +5-8 points

### 15. MedrxivClusteringP2P.v2 (Rank 27/201, Score 43.51, Gap to Top-5 14.73)
- **Strategy**: Same as #14.
- **Expected gain**: +5-8 points

---

## 9. Benchmark-Gaming vs Real Improvement

### Genuine Capability Improvements (recommended)
These improvements translate to real-world performance:

1. **Better hard negative mining** - improves all retrieval and ranking use cases
2. **Biomedical/scientific data** - genuine domain coverage gap that affects real users
3. **Financial domain data** - same; real users search financial documents
4. **Community QA data** - StackOverflow/StackExchange search is a massive real use case
5. **Cross-lingual alignment** - genuine multilingual capability improvement
6. **Clustering objective** - better topic separation helps real clustering applications

### Benchmark-Specific Optimizations (use with caution)
These primarily help benchmark scores without guaranteed real-world benefit:

1. **Training on benchmark-adjacent data** - e.g., using SemEval2015 Task 1 training split for TwitterSemEval2015. Effective for score but doesn't generalize to new Twitter tasks.
2. **Instruction-tuning for task types** - helps the model produce task-appropriate representations but may overfit to the specific evaluation protocol.
3. **Eval metric optimization** - e.g., optimizing for ndcg@10 specifically rather than broader retrieval quality.
4. **Contamination risk** - some competitors may train on test data (intentionally or through web crawl). We should NOT do this.

### Recommendation
Focus 80% of effort on genuine improvements (hard negatives, domain coverage, clustering objectives) and 20% on benchmark-aware but legitimate optimizations (instruction tuning, task-type prefixes).

---

## 10. Roadmap

### Phase 1: Quick Wins (weeks 1-2)

**Goal**: +1.5 to +2.0 points (71.50 -> 73.0-73.5, rank ~45)

**Actions**:
1. **Hard negative mining pipeline** - Re-mine hard negatives using current model + BM25, retrain with improved negatives. This alone should close much of the gap to Jasper-600M on retrieval.
   - Expected impact: +0.8-1.2 on retrieval tasks average, +0.15-0.20 overall

2. **Add StackExchange data** - Full StackExchange dump with question-duplicate pairs, title-body pairs, tagged topic pairs for clustering.
   - Expected impact: +5-8 points on CQADupstack tasks, +3-5 on StackExchangeClustering, +0.3-0.5 overall

3. **Add Twitter/social media data** - Scrape Twitter paraphrase datasets, Reddit pairs, informal text pairs.
   - Expected impact: +3-5 points on Twitter tasks, +0.15-0.25 overall

4. **Instruction prefix tuning** - Add task-type instruction prefixes (retrieval, classification, clustering, STS).
   - Expected impact: +0.3-0.5 across all task types

**Phase 1 total expected impact**: +1.5-2.5 overall score

### Phase 2: Domain Coverage (weeks 3-8)

**Goal**: +2.0 to +2.5 additional points (73.5 -> 75.5-76.0, rank ~25)

**Actions**:
1. **Biomedical data pipeline** - PubMed abstracts, CORD-19, BioASQ, BIOSSES training data, MeSH term pairs.
   - Expected impact: +4-6 on BIOSSES, +5-8 on TRECCOVID, +4-7 on bio/medrxiv clustering, +0.5-0.8 overall

2. **Financial data pipeline** - FiQA training data, SEC filings, financial news QA, FinancialPhraseBank.
   - Expected impact: +8-12 on FiQA2018, +0.2-0.3 overall

3. **Scientific document data** - S2ORC, SPECTER data, arXiv citation pairs, SCIDOCS training data.
   - Expected impact: +4-6 on SCIDOCS, +3-5 on arXiv clustering, +0.2-0.3 overall

4. **Clustering-aware training objective** - Add topic-based contrastive loss alongside retrieval/STS losses.
   - Expected impact: +3-5 on all clustering tasks, +0.6-1.0 overall

5. **News categorization data** - For TwentyNewsgroupsClustering and summarization.
   - Expected impact: +5-8 on 20Newsgroups, +0.15-0.25 overall

6. **Multi-hop reasoning data** - HotpotQA, Natural Questions (bridge entities), complex query training.
   - Expected impact: +4-6 on HotpotQA, +2-3 on ClimateFEVER, +0.2-0.3 overall

**Phase 2 total expected impact**: +2.0-3.0 additional overall score

### Phase 3: Fundamental Improvements (months 3-6)

**Goal**: +1.5 to +2.0 additional points (76.0 -> 77.5-78.0, rank ~15)

**Actions**:
1. **Backbone exploration** - Evaluate ModernBERT, DeBERTa-v3, or scaled architectures as backbone. gte-modernbert-base (73.43) shows ModernBERT's potential even at base size.
   - Expected impact: +0.5-1.5 across all tasks

2. **Curriculum learning** - Train in stages: general text -> domain-specific -> task-specific, with progressive hard negative difficulty.
   - Expected impact: +0.3-0.5 overall

3. **Multilingual alignment** - Major parallel data augmentation for bitext mining and cross-lingual tasks. Target low-resource African and South Asian languages.
   - Expected impact: significant on multilingual benchmark but modest on eng v2

4. **Scale-efficient architecture** - Token compression, mixture of experts, or other techniques to get 7B-level performance at small-model cost. Jasper-Token-Compression-600M shows this is viable.
   - Expected impact: +0.5-1.0 overall

5. **Late interaction hybrid** - Optional ColBERT-style token interaction layer for hard retrieval tasks, activated only when needed.
   - Expected impact: +2-5 on retrieval tasks, +0.3-0.5 overall

**Phase 3 total expected impact**: +1.5-3.0 additional overall score

---

## 11. Expected Impact Summary

| Phase | Timeline | Actions | Score Target | Rank Target |
|-------|----------|---------|-------------|-------------|
| Current | - | - | 71.50 | 57 |
| Phase 1 | Weeks 1-2 | Hard negatives, StackExchange, Twitter data, instruction prefixes | 73.0-73.5 | ~40-45 |
| Phase 2 | Weeks 3-8 | Biomedical, financial, scientific data, clustering objective | 75.5-76.0 | ~22-28 |
| Phase 3 | Months 3-6 | Architecture, curriculum, multilingual, scale efficiency | 77.0-78.0 | ~12-18 |

### Key Metric: Score vs. Jasper-600M (currently 74.75)
- **Phase 1** should close ~60% of the gap (71.50 -> 73.5)
- **Phase 2** should surpass Jasper (73.5 -> 76.0)
- **Phase 3** should approach the small-model frontier

### Risk Factors
1. **Catastrophic forgetting**: Adding domain data may hurt existing strong areas (STS, Classification). Use replay buffers and balanced sampling.
2. **Evaluation variance**: Some tasks (BIOSSES, SummEval) have small test sets with high variance. Score changes of 1-2 points may be noise.
3. **Competitive movement**: Other models are also improving. The leaderboard is a moving target.
4. **Data quality vs quantity**: Low-quality domain data can hurt more than help. Quality filtering is essential.

### Monitoring
After each training run, track:
- Per-task score deltas (ensure no regression > 1 point on strong tasks)
- Task-type averages (retrieval, clustering, STS, classification)
- Overall score and rank on both eng v2 and multilingual v2
- Comparison against Jasper-600M and cde-small-v2 as primary small-model competitors
