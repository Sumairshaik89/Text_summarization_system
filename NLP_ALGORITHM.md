# NLP Algorithm & Mathematical Foundations

## Multi-Input Text Summarization System

This document outlines the detailed algorithms, mathematical formulations, and step-by-step pseudocode utilized throughout the NLP preprocessing, extractive scoring, transformer abstractive summarization, chunking, and evaluation engines.

---

## 1. NLP Preprocessing Pipeline

### 1.1 Text Normalization
Given a raw text input $T_{\text{raw}}$:
1. **Unicode Canonical Decomposition & Normalization:**
   $$T_{\text{norm}} = \text{NFKC}(T_{\text{raw}})$$
   Special quote glyphs (`“`, `”`, `‘`, `’`) are mapped to standard ASCII (`"`, `'`).
2. **Contraction Expansion:**
   Matches regex patterns of English contractions against an explicit lookup table $M_{\text{contr}}$:
   $$\text{"don't"} \rightarrow \text{"do not"}, \quad \text{"it's"} \rightarrow \text{"it is"}$$
3. **Hyperlink and Noise Sanitization:**
   Stripping URL patterns $\text{https?://\S+}$ and normalizing contiguous whitespace characters.

---

### 1.2 Sentence Segmentation & Word Tokenization
1. **Protected Token Masking:**
   Abbreviations ($A = \{\text{"Dr.", "Prof.", "U.S.", "e.g.", "i.e."}\}$) and decimal numbers ($\text{\d\.\d}$) are masked to temporary sentinel tokens.
2. **Boundary Splitting:**
   Splits on boundary condition:
   $$\text{Split Pattern} = (?<=[.!?])\s+(?=[A-Z0-9\"'(\[]) \rightarrow \{S_1, S_2, \dots, S_N\}$$
3. **Word Tokenization:**
   $$S_i \rightarrow W_i = [w_{i,1}, w_{i,2}, \dots, w_{i,M}]$$

---

### 1.3 Stopword Filtering & Lemmatization with POS Tagging
1. **Stopword Filtering:**
   Given stopword set $S_{\text{stop}}$:
   $$W'_i = [w \in W_i \mid \text{lower}(w) \notin S_{\text{stop}} \land \text{isalnum}(w)]$$
2. **Part-of-Speech (POS) Mapping & WordNet Lemmatization:**
   Each token $w$ receives a Penn Treebank tag $p \in \{\text{NN, VB, JJ, RB,}\dots\}$ which is mapped to WordNet POS categories $\text{wn\_pos} \in \{n, v, a, r\}$:
   $$L_i = [\text{WordNetLemmatize}(w, \text{wn\_pos}(p)) \mid w \in W'_i]$$

---

## 2. TF-IDF & Keyword Feature Extraction

### 2.1 Term Frequency - Inverse Document Frequency
For a collection of $N$ sentences $\{S_1, S_2, \dots, S_N\}$:
1. **Sublinear Term Frequency:**
   $$\text{TF}(t, S_i) = 1 + \ln(\text{count}(t, S_i)) \quad \text{for } \text{count}(t, S_i) > 0$$
2. **Smooth Inverse Document Frequency:**
   $$\text{IDF}(t, D) = \ln\left( \frac{1 + N}{1 + |\{S_i \in D : t \in S_i\}|} \right) + 1$$
3. **TF-IDF Weight Vector:**
   $$\vec{v}_{S_i} = \left[ \text{TF}(t_1, S_i)\text{IDF}(t_1), \dots, \text{TF}(t_V, S_i)\text{IDF}(t_V) \right]$$
   Normalized via $L_2$ Euclidean norm:
   $$\hat{v}_{S_i} = \frac{\vec{v}_{S_i}}{\|\vec{v}_{S_i}\|_2}$$

### 2.2 Keyword Extraction
Top keywords $K = \{k_1, k_2, \dots, k_M\}$ are extracted by computing the mean feature weight across all sentence vectors:
$$\text{Score}(k) = \frac{1}{N}\sum_{i=1}^N \hat{v}_{S_i}[k]$$

---

## 3. Extractive Multi-Feature Sentence Scoring

Each candidate sentence $S_i$ is evaluated on five normalized features $\in [0, 1]$:

```
                  ┌───────────────────────────────────────────────┐
                  │           Sentence Scoring Model              │
                  ├───────────────────────────────────────────────┤
                  │ 1. TF-IDF Salience        (w = 0.40)          │
                  │ 2. Position Heuristic     (w = 0.20)          │
                  │ 3. Keyword Overlap        (w = 0.20)          │
                  │ 4. Length Gaussian Penalty(w = 0.10)          │
                  │ 5. Title/Premise Sim      (w = 0.10)          │
                  └───────────────────────┬───────────────────────┘
                                          │
                                          ▼
                               Composite Total Score
```

### 3.1 Mathematical Formulations

1. **TF-IDF Sentence Weight:**
   $$\text{TFIDF}(S_i) = \frac{\sum_{w \in L_i} \text{TF-IDF}(w)}{\sqrt{|L_i| + 1}}$$

2. **Position Score (Lead & Inverted Pyramid Heuristic):**
   $$\text{Pos}(S_i) = \begin{cases} 
   1.0 & \text{if } i = 0 \\ 
   0.85 & \text{if } i = 1 \\ 
   0.70 & \text{if } i = N - 1 \\ 
   \max\left(0.20, 1.0 - \frac{i}{1.5N}\right) & \text{otherwise} 
   \end{cases}$$

3. **Keyword Overlap Ratio:**
   $$\text{KW}(S_i) = \frac{|\{w \in W_i \mid \text{lower}(w) \in K\}|}{|K|}$$

4. **Sentence Length Bell-Curve Penalty:**
   Favors sentences in the ideal informative range of 15–35 words ($\mu = 20, \sigma = 12$):
   $$\text{Len}(S_i) = \exp\left( -\frac{(|W_i| - 20)^2}{2 \cdot 12^2} \right)$$

5. **Title / Premise Cosine Similarity:**
   $$\text{TitleSim}(S_i) = \frac{\hat{v}_{S_i} \cdot \hat{v}_{\text{title}}}{\|\hat{v}_{S_i}\|_2 \|\hat{v}_{\text{title}}\|_2}$$

6. **Composite Linear Scoring:**
   $$\text{TotalScore}(S_i) = w_{\text{tfidf}} \cdot \text{TFIDF}_{\text{norm}}(S_i) + w_{\text{pos}} \cdot \text{Pos}(S_i) + w_{\text{kw}} \cdot \text{KW}(S_i) + w_{\text{len}} \cdot \text{Len}(S_i) + w_{\text{title}} \cdot \text{TitleSim}(S_i)$$

### 3.2 Top-K Selection & Order Restoration
1. Rank sentences: $\text{Ranked} = \text{argsort}(\text{TotalScore}, \text{descending})$
2. Select top $K$ sentence indices where $K = \lceil N \times \text{ratio} \rceil$.
3. Sort selected indices in ascending chronological order:
   $$I_{\text{summary}} = \text{sort}(I_{\text{top-}K}, \text{ascending})$$
4. Assemble summary:
   $$\text{Summary} = \bigoplus_{i \in I_{\text{summary}}} S_i$$

---

## 4. Long Document Chunking & Hierarchical Summarization

For documents exceeding the model token limit $T_{\text{max}} = 800$:

```mermaid
graph TD
    A[Long Source Document] --> B[Sentence-Aware Sliding Window Chunker]
    B --> C1[Chunk 1: Tokens 0-800]
    B --> C2[Chunk 2: Overlap 100 + Tokens 801-1600]
    B --> C3[Chunk 3: Overlap 100 + Tokens 1601-2400]
    C1 --> D1[Transformer Summarizer]
    C2 --> D2[Transformer Summarizer]
    C3 --> D3[Transformer Summarizer]
    D1 --> E[Intermediate Summary 1]
    D2 --> F[Intermediate Summary 2]
    D3 --> G[Intermediate Summary 3]
    E & F & G --> H[Concatenate Intermediate Summaries]
    H --> I{Length <= Target?}
    I -- Yes --> J[Final Summary]
    I -- No --> K[Recursive Map-Reduce Pass]
    K --> J
```

---

## 5. ROUGE Evaluation Mathematics

Given candidate summary $C$ and human reference summary $R$:

### 5.1 ROUGE-N ($N=1$ Unigrams, $N=2$ Bigrams)
$$\text{Recall}_{\text{ROUGE-}N} = \frac{\sum_{g_n \in R} \min(\text{count}(g_n, C), \text{count}(g_n, R))}{\sum_{g_n \in R} \text{count}(g_n, R)}$$

$$\text{Precision}_{\text{ROUGE-}N} = \frac{\sum_{g_n \in C} \min(\text{count}(g_n, C), \text{count}(g_n, R))}{\sum_{g_n \in C} \text{count}(g_n, C)}$$

$$F_1 = \frac{2 \times \text{Precision}_{\text{ROUGE-}N} \times \text{Recall}_{\text{ROUGE-}N}}{\text{Precision}_{\text{ROUGE-}N} + \text{Recall}_{\text{ROUGE-}N}}$$

### 5.2 ROUGE-L (Longest Common Subsequence)
$$\text{LCS}(C, R) = \text{Length of longest shared token sequence}$$
$$\text{Recall}_{\text{ROUGE-}L} = \frac{\text{LCS}(C, R)}{|R|}, \quad \text{Precision}_{\text{ROUGE-}L} = \frac{\text{LCS}(C, R)}{|C|}$$
$$F_{1,\text{ROUGE-}L} = \frac{2 \times \text{Precision}_{\text{ROUGE-}L} \times \text{Recall}_{\text{ROUGE-}L}}{\text{Precision}_{\text{ROUGE-}L} + \text{Recall}_{\text{ROUGE-}L}}$$
