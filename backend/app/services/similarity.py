"""
Omni-Bridge AI — Similarity Scoring Service
Computes semantic similarity between schema field names using:
  1. Fuzzy string matching (difflib) — always available
  2. LLM-based semantic scoring (Groq) — when API key is configured
"""

import re
import json
from difflib import SequenceMatcher

from app.config import settings


# ─── Text Normalization ─────────────────────────────────────────────

def normalize_field_name(field: str) -> str:
    """Normalize a field name for comparison.
    Handles camelCase, snake_case, PascalCase, abbreviations.
    """
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", field)
    s = re.sub(r"[_\-]+", " ", s)
    return s.lower().strip()


ABBREVIATIONS = {
    "dob": "date of birth", "addr": "address", "ph": "phone",
    "tel": "telephone", "num": "number", "no": "number",
    "govt": "government", "dept": "department", "dist": "district",
    "app": "applicant", "fname": "first name", "lname": "last name",
    "mob": "mobile", "pin": "pincode", "id": "identifier",
    "ref": "reference", "dt": "date", "yr": "year",
    "org": "organization", "reg": "registration", "cert": "certificate",
    "lic": "license", "doc": "document",
}


def expand_abbreviations(text: str) -> str:
    words = text.split()
    return " ".join(ABBREVIATIONS.get(w, w) for w in words)


# ─── Fuzzy String Similarity ────────────────────────────────────────

def fuzzy_score(field_a: str, field_b: str) -> float:
    norm_a = expand_abbreviations(normalize_field_name(field_a))
    norm_b = expand_abbreviations(normalize_field_name(field_b))

    if norm_a == norm_b:
        return 1.0

    ratio = SequenceMatcher(None, norm_a, norm_b).ratio()

    if norm_a in norm_b or norm_b in norm_a:
        ratio = max(ratio, 0.75)

    words_a = set(norm_a.split())
    words_b = set(norm_b.split())
    if words_a and words_b:
        overlap = len(words_a & words_b) / max(len(words_a), len(words_b))
        ratio = max(ratio, overlap * 0.9)

    return round(ratio, 4)


# ─── LLM Semantic Similarity ────────────────────────────────────────

async def llm_semantic_score(field_a, field_b, desc_a="", desc_b=""):
    if not settings.llm_available:
        score = fuzzy_score(field_a, field_b)
        return {"score": score, "reasoning": f"Fuzzy match: '{normalize_field_name(field_a)}' vs '{normalize_field_name(field_b)}'"}

    try:
        from langchain_groq import ChatGroq
        from langchain_core.messages import HumanMessage, SystemMessage

        llm = ChatGroq(model=settings.groq_model, api_key=settings.groq_api_key, temperature=0, max_tokens=300)

        system_prompt = """You are a government data interoperability expert. Determine if two database field names refer to the same concept.
Respond with ONLY a JSON object: {"score": <float 0.0 to 1.0>, "reasoning": "<brief explanation>"}
Scoring: 1.0=exact same concept, 0.8-0.9=very likely same, 0.5-0.7=possibly related, 0.0-0.4=unrelated."""

        user_prompt = f'Field A: "{field_a}" {f"(Desc: {desc_a})" if desc_a else ""}\nField B: "{field_b}" {f"(Desc: {desc_b})" if desc_b else ""}\nAre they the same data concept? JSON only.'

        response = await llm.ainvoke([SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)])
        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
            content = content.strip()
        result = json.loads(content)
        return {"score": float(result.get("score", 0.0)), "reasoning": result.get("reasoning", "")}
    except Exception as e:
        score = fuzzy_score(field_a, field_b)
        return {"score": score, "reasoning": f"LLM fallback ({str(e)[:60]}). Fuzzy used."}


# ─── Combined Scoring ───────────────────────────────────────────────

async def combined_score(field_a, field_b, desc_a="", desc_b=""):
    fuzz = fuzzy_score(field_a, field_b)

    if settings.llm_available:
        llm_result = await llm_semantic_score(field_a, field_b, desc_a, desc_b)
        combined = 0.3 * fuzz + 0.7 * llm_result["score"]
        reasoning = llm_result["reasoning"]
    else:
        desc_boost = 0.0
        if desc_a and desc_b:
            desc_boost = fuzzy_score(desc_a, desc_b) * 0.2
        combined = min(fuzz + desc_boost, 1.0)
        reasoning = f"Fuzzy: {fuzz:.2f}" + (f", Desc boost: +{desc_boost:.2f}" if desc_boost > 0 else "") + f" -> {combined:.2f}"

    return {"score": round(combined, 4), "fuzzy_score": fuzz, "reasoning": reasoning}
