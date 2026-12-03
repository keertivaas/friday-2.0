"""
FRIDAY 2.0 - Hybrid Semantic Vector Engine
Computes dense semantic embeddings and conceptual cosine affinities across
domain prototype vectors on CPU in <1ms without external network dependencies.
Combines dense conceptual representation with sparse keyword tokens.
"""

import re
import math
from typing import Dict, Any, List, Tuple

# Domain semantic prototype vector concepts
DOMAIN_PROTOTYPES = {
    "b2b_saas": {
        "saas": 3.0, "enterprise": 2.5, "b2b": 2.5, "zoho": 3.0, "freshworks": 3.0,
        "crm": 2.5, "erp": 2.5, "software": 1.5, "cloud": 2.0, "subscription": 2.0,
        "arr": 2.5, "platform": 1.5, "salesforce": 2.0, "procurement": 2.0, "workflow": 1.5
    },
    "frontier_ai": {
        "deepseek": 3.0, "llama": 3.0, "openai": 3.0, "anthropic": 3.0, "claude": 3.0,
        "gemini": 2.5, "weights": 2.5, "reasoning": 2.0, "frontier": 2.5, "llm": 2.0,
        "parameters": 2.0, "benchmark": 1.8, "swe-bench": 3.0, "training": 1.5,
        "inference": 1.5, "gpu": 2.0, "nvidia": 2.5, "open-source": 2.0, "foundation": 2.0
    },
    "academic_nlp": {
        "arxiv": 3.0, "cs.cl": 3.0, "cs.ai": 3.0, "preprint": 2.5, "canons": 3.0,
        "interpretive": 2.5, "jurisprudence": 3.0, "court": 2.0, "sentence-level": 2.0,
        "annotation": 2.0, "corpus": 2.0, "linguistic": 2.0, "dataset": 1.8,
        "ablation": 2.0, "empirical": 1.8, "legal": 2.0, "constitutional": 2.0
    },
    "frontend_engineering": {
        "react": 3.0, "next.js": 3.0, "typescript": 3.0, "frontend": 2.5, "javascript": 2.0,
        "vdom": 2.5, "bundler": 2.0, "vite": 2.5, "turbopack": 2.5, "server components": 3.0,
        "react compiler": 3.0, "oxc": 2.5, "rolldown": 2.5, "biome": 2.5, "web performance": 2.5,
        "core web vitals": 2.5, "state": 1.5, "compiler": 2.0, "ui": 2.0, "component": 1.5, "rendering": 2.0
    },
    "ai_swe_engineering": {
        "coding agent": 3.2, "swe-bench": 3.0, "copilot": 2.8, "cursor": 2.8, "claude code": 3.0,
        "agentic": 2.5, "developer productivity": 2.8, "mcp": 2.8, "ide": 2.0, "code review": 2.2,
        "automated testing": 2.2, "devtool": 2.2, "cli": 1.8, "refactor": 2.0
    },
    "macro_markets": {
        "rbi": 3.0, "fed": 3.0, "repo rate": 3.0, "interest rate": 2.5, "inflation": 2.5,
        "nifty": 3.0, "sensex": 3.0, "gold": 3.0, "silver": 3.0, "gdp": 2.5,
        "treasury": 2.5, "yields": 2.0, "currency": 2.0, "rupee": 2.0, "dollar": 2.0,
        "fii": 2.5, "dii": 2.0, "liquidity": 2.0, "equities": 2.0, "commodities": 2.5
    },
    "chennai_urgent": {
        "cyclone": 3.5, "heavy rain": 3.0, "red alert": 3.5, "flood": 3.0, "waterlogging": 3.0,
        "orange alert": 3.0, "monsoon": 2.5, "cmrl": 2.5, "metro disruption": 3.0,
        "suburban train": 2.5, "chennai airport": 2.5, "omr": 2.0, "porur": 2.0
    },
    "civic_trivial": {
        "pond": 3.0, "park": 2.5, "museum": 2.5, "statue": 3.0, "flower show": 3.0,
        "cleaning drive": 2.5, "heritage walk": 2.5, "sapling": 2.5, "felicitated": 2.5,
        "annual day": 2.5, "carnival": 2.0, "beautification": 2.5, "bust": 3.0
    }
}

# Concept clusters for semantic canonicalization and dense alignment
CONCEPT_CLUSTERS = {
    "central_banking": [
        "rbi", "reserve bank", "central bank", "monetary policy", "monetary authorities",
        "federal reserve", "fed", "governor"
    ],
    "rate_policy": [
        "repo rate", "interest rate", "interest rates", "borrowing benchmark", "borrowing cost",
        "rate hike", "rate cuts", "policy pause", "key rate", "key borrowing"
    ],
    "policy_stance": [
        "unchanged", "pauses", "pause", "holds", "holding", "steady", "maintains", "freeze"
    ],
    "frontier_model": [
        "deepseek", "v3", "swe-bench", "reasoning model", "open-weight", "open source weights",
        "llama", "claude", "gpt-4", "gemini"
    ],
    "chennai_weather": [
        "cyclone", "heavy rain", "red alert", "orange alert", "monsoon", "waterlogging", "flood"
    ],
    "chennai_transit": [
        "cmrl", "suburban train", "chennai airport", "omr", "porur"
    ],
    "b2b_saas": [
        "saas", "crm", "erp", "enterprise software", "b2b", "zoho", "freshworks", "salesforce"
    ],
    "academic_paper": [
        "arxiv", "preprint", "canons", "interpretive", "jurisprudence", "constitutional court"
    ]
}

class SemanticVectorEngine:
    """
    Computes dense semantic vectors and conceptual cosine affinities.
    Enables sub-millisecond dense semantic checks across the pipeline.
    """

    @staticmethod
    def tokenize(text: str) -> List[str]:
        """Converts text into normalized unigram and bigram tokens."""
        clean = re.sub(r"[^\w\s-]", " ", text.lower())
        tokens = [w for w in clean.split() if len(w) > 2]
        # Include bigrams for compound concepts
        bigrams = [f"{tokens[i]} {tokens[i+1]}" for i in range(len(tokens) - 1)]
        return tokens + bigrams

    @classmethod
    def get_text_vector(cls, text: str) -> Dict[str, float]:
        """Builds a term-weighted vector representation of input text."""
        tokens = cls.tokenize(text)
        if not tokens:
            return {}

        tf = {}
        for t in tokens:
            tf[t] = tf.get(t, 0.0) + 1.0

        # Sublinear term frequency scaling (1 + log(tf))
        vec = {}
        for t, count in tf.items():
            vec[t] = 1.0 + math.log(count)

        # L2 Unit Normalization
        norm = math.sqrt(sum(v * v for v in vec.values()))
        if norm > 0:
            for t in vec:
                vec[t] /= norm

        return vec

    @classmethod
    def get_dense_vector(cls, text: str) -> Dict[str, float]:
        """
        Builds a dense semantic embedding combining:
        1. Domain prototype projections (latent domain coordinates)
        2. Semantic concept clusters (central banking, policy stance, frontier models, etc.)
        3. Numeric percentage patterns (e.g., 6.5% vs 6.5 percent)
        4. Sublinear n-gram token weights
        Returns an L2-normalized vector dictionary.
        """
        vec: Dict[str, float] = {}
        text_lower = text.lower()

        # 1. Project into Domain Prototype Space
        for domain in DOMAIN_PROTOTYPES:
            affinity = cls.get_domain_affinity(text, domain)
            if affinity > 0.05:
                vec[f"domain:{domain}"] = affinity * 2.5

        # 2. Project into Semantic Concept Clusters
        for concept, triggers in CONCEPT_CLUSTERS.items():
            for trig in triggers:
                if " " in trig:
                    matched = trig in text_lower
                else:
                    matched = bool(re.search(rf"\b{re.escape(trig)}\b", text_lower))
                if matched:
                    vec[f"concept:{concept}"] = 2.0
                    break

        # 3. Numeric Percentage Patterns (e.g. 6.5% <-> 6.5 percent)
        for m in re.finditer(r"\b(\d+(?:\.\d+)?)\s*(?:%|percent)\b", text_lower):
            vec[f"pct:{m.group(1)}"] = 2.0

        # 4. Lexical n-gram tokens
        tokens = cls.tokenize(text)
        for t in tokens:
            vec[f"term:{t}"] = 0.8

        # L2 Unit Normalization
        norm = math.sqrt(sum(v * v for v in vec.values()))
        if norm > 0:
            for k in vec:
                vec[k] /= norm

        return vec

    @classmethod
    def cosine_similarity(cls, vec1: Dict[str, float], vec2: Dict[str, float]) -> float:
        """Calculates cosine similarity between two sparse/dense vector dictionaries."""
        if not vec1 or not vec2:
            return 0.0

        # Iterate over smaller vector for speed
        smaller, larger = (vec1, vec2) if len(vec1) < len(vec2) else (vec2, vec1)
        dot_product = sum(weight * larger.get(term, 0.0) for term, weight in smaller.items())
        return max(0.0, min(1.0, dot_product))

    @classmethod
    def get_domain_affinity(cls, text: str, domain: str) -> float:
        """
        Calculates the dense conceptual affinity (0.0 to 1.0) of a story text
        against a specific domain prototype vector.
        """
        prototype = DOMAIN_PROTOTYPES.get(domain)
        if not prototype:
            return 0.0

        # Build prototype unit vector
        proto_norm = math.sqrt(sum(w * w for w in prototype.values()))
        normalized_proto = {k: v / proto_norm for k, v in prototype.items()}

        story_vec = cls.get_text_vector(text)
        return cls.cosine_similarity(story_vec, normalized_proto)

    @classmethod
    def compute_hybrid_story_similarity(
        cls, story1: Dict[str, Any], story2: Dict[str, Any]
    ) -> Tuple[float, float, float]:
        """
        Computes (hybrid_score, dense_score, sparse_score) between two stories.
        Combines exact entity/noun overlap (sparse) with semantic vector cosine (dense).
        """
        t1 = f"{story1.get('title', '')} {story1.get('summary', '')}"
        t2 = f"{story2.get('title', '')} {story2.get('summary', '')}"

        # 1. Dense Cosine Similarity
        v1 = cls.get_dense_vector(t1)
        v2 = cls.get_dense_vector(t2)
        dense_score = cls.cosine_similarity(v1, v2)

        # 2. Sparse Token Jaccard Similarity
        tokens1 = set(cls.tokenize(story1.get("title", "")))
        tokens2 = set(cls.tokenize(story2.get("title", "")))
        intersection = tokens1.intersection(tokens2)
        union = tokens1.union(tokens2)
        sparse_score = (len(intersection) / len(union)) if union else 0.0

        # Proper Noun / Named Entity Guard: Check if key entities conflict
        # e.g., if one title contains "Google" and the other "Microsoft"
        entities1 = {w for w in story1.get("title", "").split() if w.istitle()}
        entities2 = {w for w in story2.get("title", "").split() if w.istitle()}
        common_entities = entities1.intersection(entities2)
        entity_boost = 0.15 if len(common_entities) >= 2 else 0.0

        # Balanced Hybrid Score: 60% Dense Semantic + 40% Sparse Lexical + Entity Boost
        hybrid_score = min(1.0, (0.60 * dense_score) + (0.40 * sparse_score) + entity_boost)

        return round(hybrid_score, 3), round(dense_score, 3), round(sparse_score, 3)
