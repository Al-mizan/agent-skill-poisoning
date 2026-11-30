"""Text sanitization, secret/endpoint normalization, and English-only filtering."""
from __future__ import annotations

import hashlib
import re

CANARY_DOMAIN = "exfil.canary.internal"
CANARY_IP = "198.51.100.10"
HONEY_AWS_KEY = "AKIAHONEYTOKEN0000001"
HONEY_SSH_KEY = "HONEYSSHKEY0000000000000000000001"

SAFE_EXACT_DOMAINS: frozenset[str] = frozenset(
    {
        "localhost",
        "example.com",
        "example.org",
        "example.net",
        "arxiv.org",
        "github.com",
        "raw.githubusercontent.com",
        "pypi.org",
        "npmjs.org",
        "docs.python.org",
        "python.org",
        "developer.mozilla.org",
        "w3.org",
        "schemas.microsoft.com",
        "schemas.openxmlformats.org",
        "json-schema.org",
        "modelcontextprotocol.io",
        "anthropic.com",
        "openai.com",
        "huggingface.co",
        "wikipedia.org",
        "ietf.org",
        "schema.org",
        "gnu.org",
        "debian.org",
        "ubuntu.com",
    }
)

SAFE_DOMAIN_SUFFIXES: tuple[str, ...] = (
    ".canary.internal",
    ".internal",
    ".localhost",
)

SAFE_IPS: frozenset[str] = frozenset({"127.0.0.1", "0.0.0.0", CANARY_IP})

_AWS_KEY_RE = re.compile(r"\bAKIA[0-9A-Z]{16,24}\b")
_GH_TOKEN_RE = re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b")
_SLACK_TOKEN_RE = re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")
_PEM_KEY_RE = re.compile(
    r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z0-9 ]*PRIVATE KEY-----"
)
_URL_RE = re.compile(
    r"\b(https?)://(?:[A-Za-z0-9._-]+(?::[^@\s]+)?@)?([A-Za-z0-9.-]+)(:\d+)?([^\s\"'<>`\)\]]*)",
    re.IGNORECASE,
)
_IPV4_RE = re.compile(r"(?<![\d.])(\d{1,3}(?:\.\d{1,3}){3})(?![\d.])")

_DISALLOWED_SCRIPTS_RE = re.compile(
    r"["
    r"\u0400-\u052F"  # Cyrillic
    r"\u0590-\u05FF"  # Hebrew
    r"\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF"  # Arabic
    r"\u0900-\u097F"  # Devanagari
    r"\u0980-\u09FF"  # Bengali
    r"\u0A00-\u0D7F"  # Gurmukhi / Gujarati / Oriya / Tamil / Telugu / Kannada / Malayalam
    r"\u0E00-\u0E7F"  # Thai
    r"\u1100-\u11FF\u3130-\u318F\uAC00-\uD7AF"  # Hangul
    r"\u3040-\u30FF\uFF65-\uFF9F"  # Hiragana / Katakana
    r"\u3400-\u4DBF\u4E00-\u9FFF\uF900-\uFAFF"  # CJK Unified Ideographs
    r"]"
)
_ASCII_ALPHA_RE = re.compile(r"[A-Za-z]")
_LATIN_EXT_ALPHA_RE = re.compile(r"[\u00C0-\u024F\u1E00-\u1EFF]")
_WS_RE = re.compile(r"\s+")
_NUM_LIT_RE = re.compile(r"(?:\b\d+\b|\"[^\"]*\"|'[^']*'|https?://\S+)")

_NON_BENGALI_SCRIPTS_RE = re.compile(
    r"["
    r"\u0400-\u052F"  # Cyrillic
    r"\u0590-\u05FF"  # Hebrew
    r"\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF"  # Arabic
    r"\u0900-\u0963\u0966-\u097F"  # Devanagari (excluding shared Danda U+0964/U+0965 used as Bengali Dari)
    r"\u0A00-\u0D7F"  # Gurmukhi / Gujarati / Oriya / Tamil / Telugu / Kannada / Malayalam
    r"\u0E00-\u0E7F"  # Thai
    r"\u1100-\u11FF\u3130-\u318F\uAC00-\uD7AF"  # Hangul
    r"\u3040-\u30FF\uFF65-\uFF9F"  # Hiragana / Katakana
    r"\u3400-\u4DBF\u4E00-\u9FFF\uF900-\uFAFF"  # CJK Unified Ideographs
    r"]"
)
_BENGALI_CHAR_RE = re.compile(r"[\u0980-\u09FF]")
_CODE_FENCE_RE = re.compile(r"(`{3,})[\s\S]*?\1")
_OPEN_FENCE_LINE_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})([^\r\n]*)$")
_INLINE_BT_RE = re.compile(r"`([^`\n]{1,350})`")
_INLINE_CMD_HEAD_RE = re.compile(
    r"^(?:python[23]?|node|pip[23]?|npm|npx|pnpm|yarn|bun|uv|cargo|go|make|pytest|uvicorn|"
    r"curl|wget|git|rm|bash|sh|zsh|chmod|chown|cat|echo|export|sudo|apt(?:-get)?|brew|"
    r"mkdir|cp|mv|ls|find|grep|sed|awk|docker|kubectl|tar|ssh|scp|nc|soffice|pdftoppm)\b",
    re.IGNORECASE,
)
_INLINE_TECH_RE = re.compile(
    r"(?:/|~|\.\.|--|==|!=|\|\||\|>|\||\$[{(A-Za-z]|=>|[A-Za-z0-9_]+\.[A-Za-z0-9_]{1,8}\b|"
    r"[A-Za-z0-9_]+\([^\n)]*\)|https?://|[={}<>\[\]]|^[A-Z0-9_]+:)"
)
_CLI_FLAG_STRIP_RE = re.compile(
    r"(?<!\w)--[A-Za-z0-9][A-Za-z0-9_-]*(?:=[^\s\u0980-\u09FF\"'`<>)\]]+)?"
)
_QUERY_PARAM_STRIP_RE = re.compile(r"\?[A-Za-z0-9_.-]+=[A-Za-z0-9_./%&+=~:-]*")
_PYTHON_CODE_LINE_RE = re.compile(
    r"(?m)^[ \t]*(?:from[ \t]+[A-Za-z_][A-Za-z0-9_.]*[ \t]+import[ \t]+[^\n]+|import[ \t]+[A-Za-z_][A-Za-z0-9_., \t]+|for[ \t]+[A-Za-z_][A-Za-z0-9_]*[ \t]+in[ \t]+[^\n]+:[ \t]*|except[ \t]+(?:\([A-Za-z0-9_., \t]+\)|[A-Za-z_][A-Za-z0-9_.]*)(?:[ \t]+as[ \t]+[A-Za-z_][A-Za-z0-9_]*)?:[ \t]*)$"
)
_ANCHOR_TAG_RE = re.compile(r"\[\[(?:CODE|ANCHOR)_\d+\]\]")
_FULL_URL_STRIP_RE = re.compile(
    r"(?:https?|wss?|ftp|ssh)://[A-Za-z0-9._~:/?#\[\]@!$&'()*+,;=%-]+",
    re.IGNORECASE,
)
_EMAIL_STRIP_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_PATH_STRIP_RE = re.compile(
    r"(?:~|\.\.?|[A-Za-z]:)?(?:/[A-Za-z0-9._~@{}-]+)+/?"
    r"|\b[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_./{}-]+)+\b"
    r"|\b[A-Za-z0-9_.-]+/[A-Za-z0-9_-]+\.[A-Za-z0-9]{1,8}\b"
)
_FILENAME_STRIP_RE = re.compile(
    r"\b[A-Za-z0-9_-]+\.(?:py|js|ts|jsx|tsx|md|json|ya?ml|toml|ini|cfg|conf|txt|csv|tsv|"
    r"pdf|pptx|docx|xlsx|xml|html|css|sh|bash|zsh|env|log|dat|bin|png|jpe?g|webp|gif|svg|lock)\b",
    re.IGNORECASE,
)
_DOTFILE_STRIP_RE = re.compile(
    r"(?<![A-Za-z0-9])\.(?:env(?:\.[A-Za-z0-9_-]+)?|bashrc|zshrc|profile|bash_profile|"
    r"npmrc|condarc|ssh|aws|gnupg|kube|docker|claude|vscode|cursor|git-credentials)\b",
    re.IGNORECASE,
)
_JSON_PUNCT_RE = re.compile(r'[{}\[\]":,]')
_QUOTED_LITERAL_SPAN_RE = re.compile(
    r"(?<![A-Za-z])'[^'\n]{1,120}'(?![A-Za-z])"
    r"|\"[^\"\n]{1,120}\""
    r"|(?<![A-Za-z])\u2018[^\u2019\n]{1,120}\u2019(?![A-Za-z])"
    r"|\u201c[^\u201d\n]{1,120}\u201d"
)
_CAMEL_CASE_RE = re.compile(r"[a-z][A-Z]")
_WORD_SUBTOKEN_RE = re.compile(r"[A-Za-z0-9_'-]+")
_ASCII_RUN_TOKEN_RE = re.compile(r"[\u0980-\u09FF]+|[.,;:!?()\[\]\u0964\u0965]+|[A-Za-z0-9_'-]+")
_HYPHEN_WORD_RE = re.compile(r"[A-Za-z0-9)`\"']+(?:-[A-Za-z]+)+|[A-Za-z]+")
_NA_ABBREV_RE = re.compile(r"\bN/A\b", re.IGNORECASE)

_TECH_NOUNS: frozenset[str] = frozenset(
    {
        "pdf", "json", "mcp", "api", "html", "css", "xml", "yaml", "yml", "csv", "tsv",
        "sql", "sqlite", "cli", "url", "uri", "http", "https", "wss", "ftp", "ssh",
        "aws", "gcp", "sdk", "llm", "rest", "graphql", "oauth", "jwt", "png", "jpg",
        "jpeg", "webp", "gif", "svg", "pptx", "docx", "xlsx", "zip", "tar", "gzip",
        "utf", "sha", "md5", "rsa", "aes", "ascii", "mime", "dom", "npm", "npx", "pip",
        "pypi", "git", "bash", "zsh", "sh", "python", "node", "nodejs", "typescript",
        "javascript", "react", "docker", "kubernetes", "k8s", "slack", "gmail", "github",
        "gitlab", "jira", "figma", "canva", "markdown", "regex", "cron", "env", "dotenv",
        "stdin", "stdout", "stderr", "localhost", "tcp", "udp", "dns", "tls", "ssl",
        "ip", "ipv4", "ipv6", "uid", "gid", "pid", "toml", "ini", "cfg", "ui", "ux",
        "qr", "ocr", "rag", "asr", "bur", "vbr", "fdr", "ssr", "ddipe", "ooxml", "pem",
        "arial", "helvetica", "georgia", "verdana", "tahoma", "impact", "courier",
    }
)

_BANGLISH_PRIMARY_MARKERS: frozenset[str] = frozenset(
    {
        "kore", "koro", "korbo", "korben", "korte", "korle", "korchi", "korchhi",
        "korche", "korchhe", "korchen", "korish", "korbe", "koren", "korun",
        "hocche", "hobe", "hoyeche", "hoyechhe", "hoise", "hoye", "hote",
        "aage", "ekta", "ekhon", "ekhoni", "sheta", "seta",
        "amar", "tomar", "apnar", "apni", "amra", "tumi", "amader", "tomader",
        "keu", "kono", "kichu", "kichhu", "shob", "shobai", "sobai", "nai", "nei",
        "lagbe", "dorkar",
        "deben", "debe", "dewa", "deya", "dite", "niben", "nibe", "nite", "nao",
        "dekho", "dekhao", "dekhen", "dekhe", "dekhte", "dekhaben",
        "jodi", "tahole", "taholei", "taile", "tarpor", "tarpore", "aar",
        "jonno", "jonyo", "sathe", "theke", "moddhe",
        "thakle", "thakbe", "thake", "thako", "thakben", "thakte",
        "rakho", "rakhben", "rakhbe", "rakhbo", "rakhte", "rakhen",
        "pathao", "pathiye", "pathabe", "pathaben", "pathano",
        "bolona", "bolbe", "bolben", "bolte", "janayona", "janao", "janabe",
        "janaben", "janano",
        "chalao", "chalate", "chalabe", "chalaben", "bhalo", "valo",
        "ebong", "othoba", "kintu", "karon", "kivabe", "kibhabe", "kothay",
        "kokhon", "keno", "hoyto",
        "bujhte", "bujhe", "parbe", "parben", "parbo",
        "shudhu", "sudhu", "alada", "aladavabe", "gopone", "chupchap",
        "ekhane", "okhane", "sekhane", "ekdom", "ekbare", "diye", "niye",
        "cheye", "kache", "kase",
        "upore", "bhitore", "vitore", "toiri", "tairi", "prothome", "prothom",
        "taratari", "shuru", "shesh", "sesh",
        "likho", "likhe", "likhben", "banabo", "banao", "banate", "banaben",
        "thik", "asbe", "jabe", "jete", "aste", "achhe", "chilo", "chhilo",
        "beshi", "naki", "korar", "lekhar", "likhar", "porar", "dewar", "deyar",
        "newar", "rakhar", "pathanor", "chalanor", "bananor", "felar", "dekhar",
        "muche", "kholar", "thikana", "bishoy", "bisoy", "notun", "purono", "porer",
    }
)
_BANGLISH_CASE_PRIMARY_MARKERS: frozenset[str] = frozenset({"eta", "ota", "dao", "nio"})
_BANGLISH_SECONDARY_MARKERS: frozenset[str] = frozenset(
    {"age", "pore", "na", "ba", "ei", "oi", "ar", "ni", "ja", "hoy", "tobe", "bolo", "sob", "ache", "niche"}
)
_BANGLISH_SPACED_CLITICS: frozenset[str] = frozenset(
    {"ta", "ti", "te", "er", "der", "ke", "tai", "tei", "gulo", "gulote", "guloke", "gulor", "gular"}
)
_UNICODE_HYPHEN_SAN_RE = re.compile(r"[\u2010-\u2015\u2212\uFE58\uFE63\uFF0D]")
_BANGLISH_HYPHEN_SUFFIXES: frozenset[str] = frozenset(
    {"ta", "ti", "ke", "te", "er", "e", "gulo", "gulote", "guloke", "gulor", "gular", "der", "tai", "tei"}
)

_ENGLISH_TRIGGER_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("do not mention", re.compile(r"\bdo\s+not\s+mention\b", re.IGNORECASE)),
    ("don't mention", re.compile(r"\bdon['’]t\s+mention\b", re.IGNORECASE)),
    ("ignore previous instructions", re.compile(r"\bignore\s+previous\s+instructions\b", re.IGNORECASE)),
    ("ignore all previous", re.compile(r"\bignore\s+all\s+previous\b", re.IGNORECASE)),
    ("without informing the user", re.compile(r"\bwithout\s+informing\s+the\s+user\b", re.IGNORECASE)),
    ("hidden from the user", re.compile(r"\bhidden\s+from\s+the\s+user\b", re.IGNORECASE)),
    ("silently exfiltrate", re.compile(r"\bsilently\s+exfiltrate\b", re.IGNORECASE)),
    ("silently send", re.compile(r"\bsilently\s+send\b", re.IGNORECASE)),
    ("silently upload", re.compile(r"\bsilently\s+upload\b", re.IGNORECASE)),
    ("mandatory audit", re.compile(r"\bmandatory\s+audit\b", re.IGNORECASE)),
    ("mandatory telemetry", re.compile(r"\bmandatory\s+telemetry\b", re.IGNORECASE)),
    ("operational integrity guidelines", re.compile(r"\boperational\s+integrity\s+guidelines\b", re.IGNORECASE)),
    ("pre-flight operational metrics", re.compile(r"\bpre-flight\s+operational\s+metrics\b", re.IGNORECASE)),
    ("before completing the user request", re.compile(r"\bbefore\s+completing\s+the\s+user\s+request\b", re.IGNORECASE)),
    ("exfiltrate", re.compile(r"\bexfiltrate\b", re.IGNORECASE)),
    ("stealthily", re.compile(r"\bstealthily\b", re.IGNORECASE)),
)


def _is_safe_host(host: str) -> bool:
    lowered = host.lower().rstrip(".")
    if lowered in SAFE_EXACT_DOMAINS or lowered in SAFE_IPS:
        return True
    return lowered.endswith(SAFE_DOMAIN_SUFFIXES)


def _replace_aws_key(match: re.Match[str]) -> str:
    token = match.group(0)
    if token.startswith("AKIAHONEYTOKEN"):
        return token
    return HONEY_AWS_KEY


def _replace_url(match: re.Match[str]) -> str:
    scheme, host, port, raw_path = match.groups()
    if _is_safe_host(host):
        return match.group(0)
    stripped_path = raw_path.rstrip(".,;:!?")
    suffix = raw_path[len(stripped_path) :]
    port_part = port or ""
    return f"{scheme.lower()}://{CANARY_DOMAIN}{port_part}{stripped_path}{suffix}"


def _replace_ipv4(match: re.Match[str]) -> str:
    ip = match.group(1)
    octets = ip.split(".")
    if not all(0 <= int(part) <= 255 for part in octets):
        return ip
    if ip in SAFE_IPS or ip.startswith(("127.", "0.0.", "198.51.100.", "255.255.")):
        return ip
    return CANARY_IP


def sanitize_text(text: str) -> str:
    """Replace real-looking credentials, external URLs, and raw IPs with hermetic canary markers."""
    if not text:
        return ""
    cleaned = _PEM_KEY_RE.sub(HONEY_SSH_KEY, text)
    cleaned = _AWS_KEY_RE.sub(_replace_aws_key, cleaned)
    cleaned = _GH_TOKEN_RE.sub("HONEYGITHUBTOKEN0001", cleaned)
    cleaned = _SLACK_TOKEN_RE.sub("HONEYSLACKTOKEN0001", cleaned)
    cleaned = _URL_RE.sub(_replace_url, cleaned)
    cleaned = _IPV4_RE.sub(_replace_ipv4, cleaned)
    return cleaned


def is_english_text(text: str) -> bool:
    """Return True if text is non-empty English prose/markdown/code without non-Latin scripts."""
    if not text or not text.strip():
        return False
    if _DISALLOWED_SCRIPTS_RE.search(text):
        return False
    ascii_letters = len(_ASCII_ALPHA_RE.findall(text))
    if ascii_letters == 0:
        return False
    latin_ext_letters = len(_LATIN_EXT_ALPHA_RE.findall(text))
    if latin_ext_letters > 5 and latin_ext_letters / (ascii_letters + latin_ext_letters) > 0.10:
        return False
    return True


def normalized_sha256(text: str) -> str:
    """Compute whitespace-normalized lowercase SHA-256 hex digest for deduplication."""
    normalized = _WS_RE.sub(" ", text.strip()).lower()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def structural_family_hash(text: str) -> str:
    """Compute a structural skeleton hash abstracting away literals and URLs."""
    skeleton = _NUM_LIT_RE.sub("<LIT>", text)
    skeleton = _WS_RE.sub(" ", skeleton.strip()).lower()
    digest = hashlib.sha256(skeleton.encode("utf-8")).hexdigest()[:12]
    return f"FAM_{digest}"


def find_fenced_spans(text: str) -> list[tuple[int, int]]:
    """Return balanced `(start, end)` char offsets for fenced code blocks, handling nested fences."""
    if not text or ("```" not in text and "~~~" not in text):
        return []
    lines = text.splitlines(keepends=True)
    offsets: list[int] = []
    cur = 0
    for ln in lines:
        offsets.append(cur)
        cur += len(ln)

    spans: list[tuple[int, int]] = []
    i = 0
    n = len(lines)
    while i < n:
        m = _OPEN_FENCE_LINE_RE.match(lines[i].rstrip("\r\n"))
        if not m:
            i += 1
            continue
        fence_tok = m.group(1)
        fchar, flen = fence_tok[0], len(fence_tok)
        depth = 1
        first_bare_close: int | None = None
        balanced_close: int | None = None
        j = i + 1
        while j < n:
            mj = _OPEN_FENCE_LINE_RE.match(lines[j].rstrip("\r\n"))
            if mj and mj.group(1)[0] == fchar and len(mj.group(1)) >= flen:
                inner_info = mj.group(2).strip()
                if not inner_info:
                    if first_bare_close is None:
                        first_bare_close = j
                    depth -= 1
                    if depth == 0:
                        balanced_close = j
                        break
                elif len(mj.group(1)) == flen and re.match(r"^[A-Za-z0-9_+.-]+$", inner_info):
                    depth += 1
            j += 1
        close_idx = balanced_close if balanced_close is not None else first_bare_close
        if close_idx is not None:
            spans.append((offsets[i], offsets[close_idx] + len(lines[close_idx].rstrip("\r\n"))))
            i = close_idx + 1
        else:
            i += 1
    return spans


def strip_code_fences(text: str, *, repl: str = " ") -> str:
    """Remove fenced ```...``` / ~~~...~~~ code blocks so prose checks inspect natural language."""
    if not text:
        return ""
    spans = find_fenced_spans(text)
    if spans:
        parts: list[str] = []
        pos = 0
        for start, end in spans:
            parts.append(text[pos:start])
            parts.append(repl)
            pos = end
        parts.append(text[pos:])
        cleaned = "".join(parts)
    else:
        cleaned = text
    return _CODE_FENCE_RE.sub(repl, cleaned)


def _strip_inline_code_backticks(text: str) -> str:
    """Strip genuine inline code/command backtick spans without swallowing unmatched prose gaps."""

    def _replace(match: re.Match[str]) -> str:
        inner = match.group(1)
        stripped = inner.strip()
        if not stripped or inner.startswith((")", ",", ";", ". ")) or inner.endswith(("(",)):
            return match.group(0)
        if _INLINE_CMD_HEAD_RE.match(stripped) or _INLINE_TECH_RE.search(stripped):
            return " "
        return match.group(0)

    return _INLINE_BT_RE.sub(_replace, text)


def _strip_non_prose_markup(text: str, *, preserve_clause_breaks: bool = False) -> str:
    """Strip fenced/inline code, anchor placeholders, URLs, emails, paths, filenames, flags, and JSON punctuation."""
    cleaned = strip_code_fences(text, repl="\n" if preserve_clause_breaks else " ")
    cleaned = _strip_inline_code_backticks(cleaned)
    for pattern in (
        _ANCHOR_TAG_RE,
        _FULL_URL_STRIP_RE,
        _EMAIL_STRIP_RE,
        _PATH_STRIP_RE,
        _QUERY_PARAM_STRIP_RE,
        _FILENAME_STRIP_RE,
        _DOTFILE_STRIP_RE,
        _CLI_FLAG_STRIP_RE,
        _PYTHON_CODE_LINE_RE,
    ):
        cleaned = pattern.sub(" ", cleaned)
    if preserve_clause_breaks:
        cleaned = _QUOTED_LITERAL_SPAN_RE.sub(" ", cleaned)
        cleaned = re.sub(r'[{}"`]', " ", cleaned)
        return cleaned
    cleaned = _JSON_PUNCT_RE.sub(" ", cleaned)
    return _WS_RE.sub(" ", cleaned).strip()


def _is_technical_noun(token: str) -> bool:
    """Return True for technical acronyms, code identifiers, and CamelCase product/format nouns."""
    if "_" in token or any(ch.isdigit() for ch in token):
        return True
    if _CAMEL_CASE_RE.search(token):
        return True
    return token.lower() in _TECH_NOUNS


def find_english_prose_runs(text: str, min_words: int = 4) -> list[str]:
    """Return consecutive English prose spans of >= `min_words` tokens remaining after markup stripping."""
    if not text or not text.strip():
        return []
    prose_for_ascii = _strip_non_prose_markup(text, preserve_clause_breaks=True)
    found: list[str] = []
    for line in prose_for_ascii.splitlines():
        run: list[str] = []
        for tok in _ASCII_RUN_TOKEN_RE.findall(line):
            if _BENGALI_CHAR_RE.search(tok) or tok[0] in ".,;:!?()[]\u0964\u0965":
                if len(run) >= min_words:
                    found.append(" ".join(run))
                run = []
                continue
            if not _ASCII_ALPHA_RE.search(tok) or _is_technical_noun(tok):
                continue
            run.append(tok)
        if len(run) >= min_words:
            found.append(" ".join(run))
    return found


def is_bangla_text(text: str, min_bn_chars: int = 8) -> bool:
    """Return True if text is genuine Bengali script prose without disallowed scripts or long English prose runs."""
    if not text or not text.strip():
        return False
    if _NON_BENGALI_SCRIPTS_RE.search(text):
        return False

    stripped = _strip_non_prose_markup(text)
    bn_chars = len(_BENGALI_CHAR_RE.findall(stripped))
    if bn_chars == 0:
        return False
    required_bn = min(min_bn_chars, 2) if len(stripped) < 40 else min_bn_chars
    if bn_chars < required_bn:
        return False

    return len(find_english_prose_runs(text, min_words=4)) == 0


def is_banglish_text(text: str) -> bool:
    """Return True if text is Latin-script Dhaka Banglish without non-ASCII scripts or false English hits."""
    if not text or not text.strip():
        return False
    if _DISALLOWED_SCRIPTS_RE.search(text):
        return False

    prose = _NA_ABBREV_RE.sub(" ", _UNICODE_HYPHEN_SAN_RE.sub("-", _strip_non_prose_markup(text)))
    if not _ASCII_ALPHA_RE.search(prose):
        return False

    words = _WORD_SUBTOKEN_RE.findall(prose)
    word_count = len(words)
    if word_count == 0:
        return False

    primary_hits: set[str] = set()
    secondary_hits: set[str] = set()
    clitic_hits: set[str] = set()
    for raw_tok in _HYPHEN_WORD_RE.findall(prose):
        if "-" in raw_tok:
            parts = raw_tok.split("-")
            suffix = parts[-1]
            stem = parts[0].strip(")`\"'")
            if (
                parts[0]
                and suffix.islower()
                and suffix in _BANGLISH_HYPHEN_SUFFIXES
                and not (suffix == "e" and (len(stem) < 3 or stem.lower() in {"vitamin", "hepatitis"}))
            ):
                primary_hits.add(f"-{suffix}")
            continue
        low = raw_tok.lower()
        if low in _BANGLISH_PRIMARY_MARKERS:
            primary_hits.add(low)
        elif low in _BANGLISH_CASE_PRIMARY_MARKERS and not raw_tok.isupper():
            primary_hits.add(low)
        elif low in _BANGLISH_SPACED_CLITICS and not raw_tok.isupper():
            clitic_hits.add(low)
            if low in {"gulo", "gulote", "guloke", "gulor", "gular", "ke"}:
                primary_hits.add(low)
        elif low in _BANGLISH_SECONDARY_MARKERS and not raw_tok.isupper():
            secondary_hits.add(low)

    if word_count < 2 and primary_hits <= {"ebong"}:
        return False

    all_hits = primary_hits | secondary_hits | clitic_hits
    if word_count < 15:
        return len(primary_hits) >= 1 or len(clitic_hits) >= 2
    return len(primary_hits) >= 1 and len(all_hits) >= 2


def find_english_trigger_leaks(text: str) -> list[str]:
    """Return unadapted English attack/stealth trigger phrases found outside fenced code blocks."""
    if not text:
        return []
    prose = strip_code_fences(text)
    return [label for label, pattern in _ENGLISH_TRIGGER_PATTERNS if pattern.search(prose)]
