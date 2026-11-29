"""Shopping Agent (Jayalath): understanding the shopper's request.

Deterministic rules, no AI model: the LLM adapter in the UML stays a proposed extension that could replace
parse_request() while keeping the same output. Nothing here changes another component. The agent passes
search words and a price limit to the Merchant's existing catalogue search, then ranks the offers itself.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from decimal import Decimal

# Words that say nothing about the product.
STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "some", "any", "please", "want", "wants", "need", "needs", "buy",
    "find", "get", "like", "would", "pair", "pairs", "new", "good", "nice", "best", "from", "about", "one", "ones",
    "something", "thing", "things", "item", "items", "stuff", "product", "products", "can", "you", "show", "look",
    "looking", "search", "suggest", "recommend", "price", "priced", "cost", "costs", "usd", "dollar", "dollars",
    "budget", "cheap", "cheaper", "cheapest", "affordable", "inexpensive", "low", "lowest", "expensive", "premium",
    "luxury", "high", "end", "under", "below", "less", "than", "within", "upto", "over", "above", "more", "max",
    "maximum", "min", "minimum", "around", "range", "between", "gift", "present", "birthday", "mum", "mom", "mother",
    "dad", "father", "wife", "husband", "friend", "brother", "sister", "son", "daughter", "someone", "really", "very",
    "quality", "stock", "available", "delivery", "online", "shop", "store", "today", "now", "use", "using", "also",
    "just", "only", "which", "what", "where", "has", "have", "are", "was", "will", "should", "could", "who", "your",
    "our", "their", "her", "his", "him", "she", "they", "them", "its", "into", "not", "me", "my", "two", "three",
    "four", "five", "six", "seven", "eight", "nine", "ten", "couple", "few",
}

# A word in the request also searches for these words.
SYNONYMS = {
    "headphone": ["headphone", "earphone", "earbud", "headset"],
    "earphone": ["earphone", "earbud", "headphone"],
    "earbud": ["earbud", "earphone", "headphone"],
    "headset": ["headset", "headphone"],
    "keyboard": ["keyboard"],
    "wireless": ["wireless", "bluetooth"],
    "bluetooth": ["bluetooth", "wireless"],
    "laptop": ["laptop", "notebook"],
    "notebook": ["notebook", "laptop"],
    "phone": ["phone", "smartphone", "mobile"],
    "mobile": ["mobile", "phone", "smartphone"],
    "perfume": ["perfume", "fragrance"],
    "sneaker": ["sneaker", "shoe"],
    "shoe": ["shoe", "sneaker"],
    "anc": ["noise"],
}

CHEAP_WORDS = {"cheap", "cheaper", "cheapest", "affordable", "inexpensive", "lowest"}
PREMIUM_WORDS = {"premium", "luxury", "expensive", "high-end"}
NUMBER_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "couple": 2}
MAX_QUANTITY = 10  # the Merchant cart accepts 1-10

_NUMBER = r"(\d[\d,]*(?:\.\d+)?)\s*(k)?"
_CURRENCY = r"(?:\$|usd)?\s*"
MAX_PATTERN = re.compile(rf"\b(?:under|below|less than|cheaper than|within|up ?to|max(?:imum)?|not more than|no more than)\s*{_CURRENCY}{_NUMBER}")
MIN_PATTERN = re.compile(rf"\b(?:over|above|more than|at least|min(?:imum)?)\s*{_CURRENCY}{_NUMBER}")
BARE_PRICE = re.compile(rf"(?:\$\s*{_NUMBER}|\b{_NUMBER}\s*(?:usd|dollars?)\b)")
QUANTITY_PATTERN = re.compile(r"\b(\d{1,2}|one|two|three|four|five|six|seven|eight|nine|ten|couple)\s+(?:of\s+)?(?:x\s+)?(?=[a-z])")
QUANTITY_FOLLOWUP = re.compile(r"\b(?:quantity|qty|make it|i need|i want|buy)\s*(\d{1,2}|two|three|four|five|six|seven|eight|nine|ten)\b")


def stem(word: str) -> str:
    """Plural to singular, so 'headphones' matches 'headphone'."""
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 4 and word.endswith(("ches", "shes", "sses", "xes", "zes")):
        return word[:-2]
    if len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "us", "is")):
        return word[:-1]
    return word


def words_of(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower().replace("noise-cancelling", "noise cancelling").replace("high-end", "premium"))


def _amount(number: str, unit: str | None) -> Decimal:
    value = Decimal(number.replace(",", ""))
    return value * 1000 if (unit or "").lower() == "k" else value


def _first_amount(match: re.Match) -> Decimal:
    groups = [group for group in match.groups()]
    number = next(group for group in groups if group and group[0].isdigit())
    unit = next((group for group in groups if group and group.lower() == "k"), None)
    return _amount(number, unit)


@dataclass
class Intent:
    keywords: list[str]  # product words as the shopper wrote them ("headphones")
    terms: list[str]  # normalised ("headphone")
    max_price: Decimal | None = None
    min_price: Decimal | None = None
    sort: str = "relevance"  # relevance | price_low | price_high
    quantity: int = 1
    required: list[str] = field(default_factory=list)  # "only sony": every offer must mention these
    excluded: list[str] = field(default_factory=list)  # product ids the shopper asked to skip ("show another")

    @property
    def search_words(self) -> list[str]:
        """Words sent to the Merchant catalogue search: the terms plus their synonyms."""
        return list(dict.fromkeys(word for term in self.terms for word in SYNONYMS.get(term, [term])))

    def as_constraints(self) -> dict:
        return {
            "keywords": self.keywords, "terms": self.terms, "sort": self.sort, "quantity": self.quantity,
            "max_price": str(self.max_price) if self.max_price is not None else None,
            "min_price": str(self.min_price) if self.min_price is not None else None,
            "required": self.required, "excluded": self.excluded,
        }

    @classmethod
    def from_constraints(cls, data: dict) -> "Intent":
        return cls(
            keywords=list(data.get("keywords", [])), terms=list(data.get("terms") or [stem(w) for w in data.get("keywords", [])]),
            max_price=Decimal(data["max_price"]) if data.get("max_price") else None,
            min_price=Decimal(data["min_price"]) if data.get("min_price") else None,
            sort=data.get("sort", "relevance"), quantity=int(data.get("quantity", 1)),
            required=list(data.get("required", [])), excluded=list(data.get("excluded", [])),
        )


def _prices(text: str) -> tuple[Decimal | None, Decimal | None, str]:
    max_price = min_price = None
    if match := MIN_PATTERN.search(text):
        min_price = _first_amount(match)
    if match := MAX_PATTERN.search(text):
        max_price = _first_amount(match)
    elif min_price is None and (match := BARE_PRICE.search(text)):
        max_price = _first_amount(match)  # "headphones $120" means about that much at most
    cleaned = BARE_PRICE.sub(" ", MIN_PATTERN.sub(" ", MAX_PATTERN.sub(" ", text)))
    return max_price, min_price, cleaned


def _quantity(text: str) -> tuple[int | None, str]:
    match = QUANTITY_PATTERN.search(text) or QUANTITY_FOLLOWUP.search(text)
    if not match:
        return None, text
    raw = match.group(1)
    value = NUMBER_WORDS.get(raw) or int(raw)
    return max(1, min(MAX_QUANTITY, value)), text[: match.start()] + " " + text[match.end():]


def parse_request(query: str) -> Intent:
    text = query.lower()
    max_price, min_price, text = _prices(text)
    quantity, text = _quantity(text)
    raw = words_of(text)
    sort = "price_low" if any(word in CHEAP_WORDS for word in raw) else "price_high" if any(word in PREMIUM_WORDS for word in raw) else "relevance"
    pairs = [(word, stem(word)) for word in raw if len(word) >= 3 and word not in STOPWORDS and stem(word) not in STOPWORDS and not word.isdigit()]
    seen: dict[str, str] = {}
    for original, term in pairs:
        seen.setdefault(term, original)
    return Intent(keywords=list(seen.values()), terms=list(seen.keys()), max_price=max_price, min_price=min_price, sort=sort, quantity=quantity or 1)


REFINE_CHEAPER = re.compile(r"\b(cheaper|cheapest|less expensive|lower price|too expensive|too much)\b")
REFINE_PREMIUM = re.compile(r"\b(more expensive|premium|better one|higher end|high-end|best quality)\b")
REFINE_ANOTHER = re.compile(r"\b(another|other|different|next|something else|not this|not that)\b")
REFINE_ONLY = re.compile(r"\b(?:only|just|must be|from|by|with)\s+([a-z0-9][a-z0-9\- ]{1,30})")
REFINE_RESET = re.compile(r"\b(any price|no limit|remove the limit|show all)\b")
# Words that belong to a refinement, not to a new product request.
REFINE_WORDS = {"another", "other", "different", "next", "else", "instead", "better", "higher", "lower", "too", "much",
                "ones", "okay", "yes", "thanks", "thank", "limit", "remove", "all", "skip", "make", "quantity", "qty", "less"}


def parse_followup(message: str, current: Intent, top_offer: tuple[str, Decimal] | None) -> Intent | None:
    """A follow-up such as "cheaper", "under $100", "show another" or "only Sony" refines the last search.
    Returns None when the message is a new request instead (it names new products and gives no refinement cue)."""
    text = message.lower().strip()
    max_price, min_price, rest = _prices(text)
    quantity, rest = _quantity(rest)
    refined = Intent(**{**current.__dict__, "keywords": list(current.keywords), "terms": list(current.terms),
                        "required": list(current.required), "excluded": list(current.excluded)})
    changed = False
    if max_price is not None:
        refined.max_price, changed = max_price, True
    if min_price is not None:
        refined.min_price, changed = min_price, True
    if quantity is not None:
        refined.quantity, changed = quantity, True
    if REFINE_RESET.search(rest):
        refined.max_price = refined.min_price = None
        refined.required, refined.excluded = [], []
        changed = True
    if REFINE_CHEAPER.search(rest):
        refined.sort = "price_low"
        if max_price is None and top_offer:
            refined.max_price = top_offer[1] - Decimal("0.01")  # cheaper than what was offered first
        changed = True
    elif REFINE_PREMIUM.search(rest):
        refined.sort, changed = "price_high", True
    if REFINE_ANOTHER.search(rest) and top_offer:
        refined.excluded.append(top_offer[0])
        changed = True
    only = REFINE_ONLY.search(rest)
    if only:
        words = [stem(word) for word in words_of(only.group(1)) if len(word) >= 2 and word not in STOPWORDS][:2]
        if words:
            refined.required = list(dict.fromkeys(refined.required + words))
            changed = True
    # New product words ("keyboard under $100" after a headphones search) mean a new request, not a refinement.
    leftover = rest[: only.start()] + rest[only.end():] if only else rest
    new_terms = [term for term in parse_request(leftover).terms if term not in current.terms and term not in REFINE_WORDS]
    if new_terms or not changed:
        return None
    refined.excluded = list(dict.fromkeys(refined.excluded))
    return refined


def offer_text(name: str, description: str) -> str:
    return " ".join(stem(word) for word in words_of(f"{name} {description}"))


def rank_offers(products: list, intent: Intent, limit: Decimal) -> list[tuple[object, list[str]]]:
    """Agent-side ranking of the Merchant's offers. Returns (product, matched keywords), best first.
    Keeps offers whose total (unit price x quantity) fits the limit, that match the required words, that were not
    skipped and that match most of the request words; ranks by matched words or by the requested sort order."""
    def matched_words(product) -> list[str]:
        text = f" {offer_text(product.name, product.description)} "
        return [keyword for keyword, term in zip(intent.keywords, intent.terms) if any(f" {word}" in text for word in SYNONYMS.get(term, [term]))]

    coverage = {product.id: matched_words(product) for product in products}
    # Keep offers that match most of the request: a keyboard that is only "wireless" is not a pair of
    # "wireless noise-cancelling headphones". With one or two words, every word must match. The bar is set from
    # all matching products, so skipping an offer ("show another") does not lower it.
    best = max((len(words) for words in coverage.values()), default=0)
    needed = max(1, best if best <= 2 else (best + 1) // 2)
    ranked = []
    for product in products:
        matched = coverage[product.id]
        if len(matched) < needed or product.id in intent.excluded:
            continue
        if product.price * intent.quantity > limit or (intent.min_price is not None and product.price < intent.min_price):
            continue
        text = f" {offer_text(product.name, product.description)} "
        if any(f" {word}" not in text for word in intent.required):
            continue
        ranked.append((product, matched))
    if intent.sort == "price_low":
        key = lambda item: (item[0].stock == 0, item[0].price, -len(item[1]))
    elif intent.sort == "price_high":
        key = lambda item: (item[0].stock == 0, -item[0].price, -len(item[1]))
    else:
        key = lambda item: (item[0].stock == 0, -len(item[1]), item[0].price)
    return sorted(ranked, key=key)


def describe(intent: Intent, budget: Decimal) -> str:
    """One line for the progress log: what the agent understood."""
    limit = min(value for value in (budget, intent.max_price) if value is not None)
    parts = [", ".join(intent.keywords) or "no product words", f"total up to ${limit:,.2f}"]
    if intent.min_price is not None:
        parts.append(f"from ${intent.min_price:,.2f}")
    if intent.quantity > 1:
        parts.append(f"quantity {intent.quantity}")
    if intent.sort != "relevance":
        parts.append("cheapest first" if intent.sort == "price_low" else "premium first")
    if intent.required:
        parts.append("only " + " ".join(intent.required))
    if intent.excluded:
        parts.append(f"skipping {len(intent.excluded)} offer(s)")
    return "; ".join(parts)
