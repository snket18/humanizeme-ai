import os
import random
import re
from typing import Dict, List, Optional, Tuple
import httpx

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

# Regex to capture common academic citations and references
CITATION_PATTERN = re.compile(
    r"(\[\s*\d+(?:\s*[-–,]\s*\d+)*\s*\]"
    r"|\([A-Z][A-Za-z\-]+(?:\s+(?:et\s+al\.|&\s+[A-Z][A-Za-z\-]+|and\s+[A-Z][A-Za-z\-]+))?,\s*\d{4}[a-z]?(?:;\s*[A-Z][A-Za-z\-]+[^)]*\d{4}[a-z]?)*\)"
    r"|\b(?:Fig\.|Figure|Table|Eq\.|Equation)\s*\(?\d+(?:\.\d+)?\)?)"
)

# Multi-word academic & AI-style phrase replacements (each maps to varied natural alternatives)
PHRASE_REPLACEMENTS: List[Tuple[str, List[str]]] = [
    (r"\bin today's rapidly evolving\b", ["in the current", "within today's", "across modern"]),
    (r"\bit is worth noting that\b", ["notably,", "importantly,", "as seen here,"]),
    (r"\bit is important to note that\b", ["crucially,", "importantly,", "we should note that"]),
    (r"\bit can be observed that\b", ["we observe that", "the data show that", "clearly,"]),
    (r"\bdue to the fact that\b", ["because", "since", "given that"]),
    (r"\bin order to\b", ["to", "so as to"]),
    (r"\ba significant number of\b", ["many", "numerous", "several"]),
    (r"\ba plethora of\b", ["many", "numerous", "a wide range of"]),
    (r"\bplays a vital role in\b", ["strongly shapes", "directly influences", "is central to"]),
    (r"\bplays a crucial role in\b", ["is central to", "strongly affects", "drives"]),
    (r"\bwith respect to\b", ["regarding", "for", "concerning"]),
    (r"\bin terms of\b", ["regarding", "for", "when considering"]),
    (r"\bas a consequence of\b", ["because of", "following", "resulting from"]),
    (r"\bfor the purpose of\b", ["to", "for"]),
    (r"\bin the context of\b", ["within", "during", "for"]),
    (r"\bthis paper presents\b", ["here, we introduce", "this work outlines", "we present"]),
    (r"\bthis study aims to\b", ["our study seeks to", "we set out to", "here we aim to"]),
    (r"\bthe results demonstrate that\b", ["our findings show that", "the data indicate that", "these results confirm that"]),
    (r"\bshed light on\b", ["clarify", "explain", "reveal"]),
    (r"\bpave the way for\b", ["open paths toward", "enable", "set the stage for"]),
    (r"\bdelve into\b", ["examine", "investigate", "look closely at"]),
    (r"\bdelving into\b", ["examining", "investigating", "exploring"]),
    (r"\btestament to\b", ["evidence of", "proof of", "a clear sign of"]),
    (r"\bcomprehensive overview\b", ["broad review", "detailed survey", "thorough look"]),
    (r"\bin conclusion,\s*", ["Taken together, ", "Overall, ", "To sum up, "]),
    (r"\bfurthermore,\s*", ["In addition, ", "Beyond that, ", "Also, "]),
    (r"\bmoreover,\s*", ["Besides this, ", "On top of that, ", "What is more, "]),
    (r"\bconsequently,\s*", ["As a result, ", "Therefore, ", "Because of this, "]),
    (r"\badditionally,\s*", ["Also, ", "In addition, ", "Along with this, "]),
    (r"\bnevertheless,\s*", ["Even so, ", "Still, ", "Yet, "]),
    (r"\bhowever,\s*", ["Still, ", "Yet, ", "Even so, "]),
]

# Single-word academic synonym variations
WORD_REPLACEMENTS: List[Tuple[str, List[str]]] = [
    (r"\bdelve\b", ["explore", "examine", "probe"]),
    (r"\btapestry\b", ["framework", "network", "structure"]),
    (r"\bpivotal\b", ["central", "key", "decisive"]),
    (r"\bparamount\b", ["essential", "primary", "critical"]),
    (r"\bmultifaceted\b", ["complex", "varied", "layered"]),
    (r"\bnuanced\b", ["subtle", "fine-grained", "detailed"]),
    (r"\bintricate\b", ["complex", "detailed", "elaborate"]),
    (r"\butilize\b", ["use", "apply", "employ"]),
    (r"\butilizing\b", ["using", "applying", "employing"]),
    (r"\butilization\b", ["use", "application", "adoption"]),
    (r"\bfacilitate\b", ["enable", "support", "assist"]),
    (r"\bfacilitating\b", ["enabling", "supporting", "helping"]),
    (r"\bleverage\b", ["apply", "use", "draw on"]),
    (r"\bleveraging\b", ["applying", "using", "drawing on"]),
    (r"\bunderscore\b", ["highlight", "emphasize", "point to"]),
    (r"\bunderscores\b", ["highlights", "emphasizes", "shows"]),
    (r"\bfoster\b", ["encourage", "promote", "support"]),
    (r"\bfostering\b", ["encouraging", "promoting", "building"]),
    (r"\bseamless\b", ["smooth", "fluid", "clean"]),
    (r"\bseamlessly\b", ["smoothly", "cleanly", "effortlessly"]),
    (r"\bcutting-edge\b", ["modern", "recent", "advanced"]),
    (r"\bgroundbreaking\b", ["novel", "new", "original"]),
    (r"\bmeticulous\b", ["careful", "thorough", "rigorous"]),
    (r"\bmeticulously\b", ["carefully", "thoroughly", "closely"]),
    (r"\blandscape\b", ["field", "area", "domain"]),
    (r"\brealm\b", ["domain", "area", "field"]),
    (r"\bmethodologies\b", ["methods", "approaches", "procedures"]),
    (r"\bmethodology\b", ["method", "approach", "procedure"]),
    (r"\bframeworks\b", ["systems", "models", "architectures"]),
    (r"\bframework\b", ["system", "model", "structure"]),
    (r"\bdemonstrate\b", ["show", "indicate", "confirm"]),
    (r"\bdemonstrates\b", ["shows", "indicates", "confirms"]),
    (r"\bsignificantly\b", ["markedly", "notably", "substantially"]),
    (r"\bsubstantial\b", ["considerable", "notable", "large"]),
    (r"\bsubstantially\b", ["considerably", "markedly", "greatly"]),
    (r"\brobust\b", ["strong", "reliable", "resilient"]),
    (r"\boptimal\b", ["best", "ideal", "most effective"]),
    (r"\bnumerous\b", ["many", "several", "multiple"]),
    (r"\bimplement\b", ["build", "apply", "put in place"]),
    (r"\bimplemented\b", ["built", "applied", "deployed"]),
    (r"\bevaluate\b", ["assess", "test", "measure"]),
    (r"\bevaluation\b", ["assessment", "testing", "analysis"]),
    (r"\bobtained\b", ["collected", "gathered", "recorded"]),
    (r"\bindicates\b", ["suggests", "shows", "points to"]),
    (r"\btherefore\b", ["thus", "so", "hence"]),
    (r"\bwhereas\b", ["while", "although"]),
    (r"\bapproximately\b", ["about", "roughly", "around"]),
    (r"\bpredominantly\b", ["mainly", "mostly", "largely"]),
    (r"\bsubsequently\b", ["later", "afterward", "then"]),
]


def mask_citations(text: str) -> Tuple[str, Dict[str, str]]:
    """Replace academic citations with stable tokens so rewriting never alters them."""
    mapping: Dict[str, str] = {}

    def _repl(match: re.Match) -> str:
        key = f"[[CIT_{len(mapping)}]]"
        mapping[key] = match.group(0)
        return key

    masked = CITATION_PATTERN.sub(_repl, text)
    return masked, mapping


def restore_citations(text: str, mapping: Dict[str, str]) -> str:
    """Restore masked citations back into the rewritten text."""
    restored = text
    for key, original in mapping.items():
        restored = restored.replace(key, original)
    return restored


async def check_ollama_status() -> Dict[str, object]:
    """Check if local Ollama is reachable and return installed models."""
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            resp = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            if resp.status_code == 200:
                data = resp.json()
                models = [m["name"] for m in data.get("models", []) if "name" in m]
                return {
                    "available": True,
                    "base_url": OLLAMA_BASE_URL,
                    "models": models,
                }
    except Exception:
        pass
    return {
        "available": False,
        "base_url": OLLAMA_BASE_URL,
        "models": [],
    }


def _build_system_prompt(intensity: str, tone: str, preserve_citations: bool) -> str:
    intensity_map = {
        "light": "Make light, natural edits to improve flow and remove robotic phrasing while keeping most of the original structure.",
        "balanced": "Substantially rephrase sentences, vary sentence lengths (mix concise statements with complex academic clauses), and eliminate AI-typical transitions.",
        "deep": "Thoroughly restructure paragraphs and sentences from the ground up with fresh academic wording, strong burstiness (varied rhythm), and natural scholarly voice.",
    }
    tone_map = {
        "academic": "Use clear, natural scholarly academic prose suitable for peer-reviewed papers.",
        "journal": "Use concise, rigorous journal-style prose (IEEE/Nature style) with active voice where appropriate.",
        "thesis": "Use thoughtful, articulate graduate thesis prose with smooth logical progression.",
    }

    citation_rule = (
        "CRITICAL: Keep every placeholder token like [[CIT_0]], [[CIT_1]] completely intact and in the exact logical position."
        if preserve_citations
        else "Preserve all factual claims, numbers, and references accurately."
    )

    return (
        "You are an expert academic editor specializing in making research papers sound authentically human-written.\n"
        f"{intensity_map.get(intensity, intensity_map['balanced'])}\n"
        f"{tone_map.get(tone, tone_map['academic'])}\n"
        f"{citation_rule}\n"
        "Rules:\n"
        "1. Never use AI clichés such as 'delve', 'tapestry', 'paramount', 'pivotal', 'furthermore', 'moreover', 'it is worth noting', 'multifaceted', 'underscore', 'landscape', or 'testament'.\n"
        "2. Vary sentence length and sentence openings naturally.\n"
        "3. Do NOT add commentary, headings, markdown formatting, or explanations. Return ONLY the rewritten paragraph text."
    )


def _match_case(replacement: str, original: str) -> str:
    if original and original[0].isupper():
        return replacement[0].upper() + replacement[1:]
    return replacement


def _restructure_sentence(sentence: str, intensity: str, rng: random.Random) -> str:
    """Restructure sentence clauses to increase burstiness and lower n-gram overlap."""
    s = sentence.strip()
    if not s:
        return s

    # Split long sentences on ", which " or "; " in balanced/deep mode
    if intensity in ("balanced", "deep") and len(s.split()) > 22:
        if "; " in s:
            parts = s.split("; ", 1)
            second = parts[1].strip()
            if second:
                second = second[0].upper() + second[1:]
                return f"{parts[0].rstrip('.')}. {second}"
        m_which = re.search(r",\s+which\s+(.+)", s)
        if m_which and len(m_which.group(1).split()) >= 5:
            head = s[: m_which.start()].rstrip(".")
            tail = m_which.group(1).strip()
            return f"{head}. This {tail}"

    # Invert leading subordinate clauses (e.g., "Although X, Y." -> "Y, although X.")
    if intensity == "deep":
        m_sub = re.match(r"^(Although|Because|While|When|Since)\s+([^,]{12,90}),\s+(.+?)([.!?])$", s)
        if m_sub and rng.random() < 0.7:
            conj, clause1, clause2, punct = m_sub.groups()
            clause2_cap = clause2[0].upper() + clause2[1:]
            clause1_low = clause1[0].lower() + clause1[1:]
            return f"{clause2_cap}, {conj.lower()} {clause1_low}{punct}"

    return s


def nlp_fallback_humanize(text: str, intensity: str = "balanced") -> str:
    """Enhanced rule-based Python NLP paraphraser when Ollama is offline."""
    rng = random.Random(hash(text) & 0xFFFFFFFF)
    result = text

    # 1. Multi-word phrase paraphrasing
    for pattern, choices in PHRASE_REPLACEMENTS:
        result = re.sub(
            pattern,
            lambda m, c=choices: _match_case(rng.choice(c), m.group(0)),
            result,
            flags=re.IGNORECASE,
        )

    # 2. Word-level academic synonym variation
    word_prob = 0.55 if intensity == "light" else (0.85 if intensity == "balanced" else 1.0)
    for pattern, choices in WORD_REPLACEMENTS:
        def _word_repl(m: re.Match, c: List[str] = choices) -> str:
            if rng.random() > word_prob:
                return m.group(0)
            return _match_case(rng.choice(c), m.group(0))

        result = re.sub(pattern, _word_repl, result, flags=re.IGNORECASE)

    # 3. Sentence-level clause restructuring for burstiness & lower overlap
    protected = re.sub(r"\b(et al|e\.g|i\.e|Fig|Eq|Dr|Prof|vs|No|Vol)\.", r"\1<DOT>", result)
    raw_sents = re.split(r"(?<=[.!?])\s+", protected.strip())
    rebuilt = [
        _restructure_sentence(s.replace("<DOT>", "."), intensity, rng)
        for s in raw_sents
        if s.strip()
    ]
    result = " ".join(rebuilt)

    # Clean up spacing and double punctuation
    result = re.sub(r"\s{2,}", " ", result)
    result = re.sub(r"\.\.+", ".", result)
    return result.strip()


OPENAI_COMPAT_PROVIDERS = [
    {
        "name": "gemini",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "env_keys": ("GEMINI_KEY", "GEMINI_API_KEY"),
        "model": "gemini-2.5-flash",
    },
    {
        "name": "groq",
        "base_url": "https://api.groq.com/openai/v1",
        "env_keys": ("GROQ_KEY", "GROQ_API_KEY"),
        "model": "qwen/qwen3-32b",
    },
    {
        "name": "openrouter",
        "base_url": "https://openrouter.ai/api/v1",
        "env_keys": ("OPENROUTER_KEY", "OPENROUTER_API_KEY"),
        "model": "qwen/qwen3-next-80b-a3b-instruct:free",
    },
    {
        "name": "openai",
        "base_url": "https://api.openai.com/v1",
        "env_keys": ("OPENAI_KEY", "OPENAI_API_KEY"),
        "model": "gpt-4o-mini",
    },
]


def _resolve_env_key(env_keys: Tuple[str, ...]) -> str:
    for k in env_keys:
        val = os.getenv(k, "").strip()
        if val:
            return val
    return ""


async def _call_openai_compat(
    base_url: str,
    model_name: str,
    api_key: str,
    system_prompt: str,
    user_text: str,
    temperature: float,
) -> Tuple[int, str, str]:
    """Call an OpenAI-compatible /chat/completions endpoint. Returns (status, text, error)."""
    async with httpx.AsyncClient(timeout=90.0) as client:
        resp = await client.post(
            f"{base_url.rstrip('/')}/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": model_name,
                "temperature": temperature,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {
                        "role": "user",
                        "content": f"Rewrite the following academic paragraph so it sounds naturally human-written and has minimal overlap with the original wording:\n\n{user_text}",
                    },
                ],
            },
        )
        if resp.status_code == 200:
            data = resp.json()
            content = data["choices"][0]["message"]["content"].strip()
            # Strip <think>...</think> blocks if a reasoning model (e.g. Qwen3) emits them
            content = re.sub(r"<think>.*?</think>\s*", "", content, flags=re.DOTALL).strip()
            return 200, content, ""
        try:
            err_msg = resp.json().get("error", {}).get("message", resp.text[:200])
        except Exception:
            err_msg = f"HTTP {resp.status_code}"
        return resp.status_code, "", err_msg


async def _rewrite_with_failover(
    system_prompt: str,
    user_text: str,
    temperature: float,
    provider: str,
    api_key: Optional[str] = None,
) -> Tuple[str, str]:
    """
    Rewrite a paragraph using a single provider or automatic failover
    (Gemini -> Groq -> OpenRouter) on 429 / 5xx errors.
    """
    if provider == "auto":
        candidates = [p for p in OPENAI_COMPAT_PROVIDERS if p["name"] in ("gemini", "groq", "openrouter")]
        attempted = 0
        last_err = "No API keys configured."
        for p in candidates:
            key = _resolve_env_key(p["env_keys"])
            if not key and api_key:
                # Allow a single UI key to be used if it matches the provider prefix
                if p["name"] == "gemini" and api_key.startswith("AIza"):
                    key = api_key
                elif p["name"] == "groq" and api_key.startswith("gsk_"):
                    key = api_key
                elif p["name"] == "openrouter" and api_key.startswith("sk-or-"):
                    key = api_key
            if not key:
                continue
            attempted += 1
            status, text_out, err = await _call_openai_compat(
                p["base_url"], p["model"], key, system_prompt, user_text, temperature
            )
            if status == 200 and text_out:
                return text_out, f"{p['name']}:{p['model']}"
            last_err = f"{p['name']} ({status}): {err}"
            if status == 429 or status >= 500:
                continue  # rate-limited or down -> try next provider
            raise ValueError(last_err)

        if attempted == 0:
            raise ValueError(
                "No API keys found. Set GEMINI_KEY, GROQ_KEY, or OPENROUTER_KEY in backend/.env or paste a key in the UI."
            )
        raise ValueError(f"All providers exhausted. Last error: {last_err}")

    # Single explicit provider (gemini | groq | openrouter | openai)
    spec = next((p for p in OPENAI_COMPAT_PROVIDERS if p["name"] == provider), None)
    if not spec:
        raise ValueError(f"Unknown provider: {provider}")
    key = (api_key or "").strip() or _resolve_env_key(spec["env_keys"])
    if not key:
        raise ValueError(f"Please enter your {provider.upper()} API key or set {spec['env_keys'][0]} in backend/.env.")

    status, text_out, err = await _call_openai_compat(
        spec["base_url"], spec["model"], key, system_prompt, user_text, temperature
    )
    if status == 200 and text_out:
        return text_out, f"{spec['name']}:{spec['model']}"
    raise ValueError(f"{provider.upper()} API error ({status}): {err}")


async def humanize_text(
    text: str,
    provider: str = "auto",
    api_key: Optional[str] = None,
    model: Optional[str] = None,
    intensity: str = "balanced",
    tone: str = "academic",
    preserve_citations: bool = True,
) -> Tuple[str, str]:
    """
    Humanize a research paper text paragraph by paragraph.
    Returns (humanized_text, engine_used).
    """
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]
    if not paragraphs:
        return "", "none"

    system_prompt = _build_system_prompt(intensity, tone, preserve_citations)
    temperature = 0.55 if intensity == "light" else (0.75 if intensity == "balanced" else 0.92)
    output_paragraphs: List[str] = []

    # 1. Cloud OpenAI-compatible providers (auto failover | gemini | groq | openrouter | openai)
    if provider in ("auto", "gemini", "groq", "openrouter", "openai"):
        used_engine = provider
        for para in paragraphs:
            if len(para.split()) < 6:
                output_paragraphs.append(para)
                continue
            working_text = para
            citation_map: Dict[str, str] = {}
            if preserve_citations:
                working_text, citation_map = mask_citations(para)
            rewritten, used_engine = await _rewrite_with_failover(
                system_prompt, working_text, temperature, provider, api_key
            )
            if preserve_citations:
                rewritten = restore_citations(rewritten, citation_map)
            output_paragraphs.append(rewritten)
        return "\n\n".join(output_paragraphs), used_engine

    # 2. Local Ollama
    if provider == "ollama":
        ollama_info = await check_ollama_status()
        if not ollama_info["available"] or not ollama_info["models"]:
            raise ValueError("Ollama is not running locally. Start Ollama or switch to Auto / Gemini / Groq / OpenRouter.")
        available_models: List[str] = ollama_info["models"]  # type: ignore
        selected_model = model if (model and model in available_models) else available_models[0]
        async with httpx.AsyncClient(timeout=120.0) as client:
            for para in paragraphs:
                if len(para.split()) < 6:
                    output_paragraphs.append(para)
                    continue
                working_text = para
                citation_map = {}
                if preserve_citations:
                    working_text, citation_map = mask_citations(para)
                resp = await client.post(
                    f"{OLLAMA_BASE_URL}/api/chat",
                    json={
                        "model": selected_model,
                        "stream": False,
                        "options": {"temperature": temperature, "top_p": 0.9},
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": f"Rewrite the following academic paragraph:\n\n{working_text}"},
                        ],
                    },
                )
                resp.raise_for_status()
                rewritten = resp.json().get("message", {}).get("content", "").strip()
                if preserve_citations:
                    rewritten = restore_citations(rewritten, citation_map)
                output_paragraphs.append(rewritten or para)
        return "\n\n".join(output_paragraphs), f"ollama:{selected_model}"

    # 3. Local Python NLP fallback
    for para in paragraphs:
        if len(para.split()) < 6:
            output_paragraphs.append(para)
            continue
        working_text = para
        citation_map = {}
        if preserve_citations:
            working_text, citation_map = mask_citations(para)
        rewritten = nlp_fallback_humanize(working_text, intensity)
        if preserve_citations:
            rewritten = restore_citations(rewritten, citation_map)
        output_paragraphs.append(rewritten)

    return "\n\n".join(output_paragraphs), "python-nlp-fallback"
