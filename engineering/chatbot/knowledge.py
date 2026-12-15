"""Read-only manifest knowledge loader for the G-180 T3 chatbot prototype.

Loads ONLY approved read-only files under project_manifests/ (never reads
PDFs at runtime, never modifies project_sources/ or manifests). Every
retrieved item carries all 7 mandatory provenance fields:
  source_file, sha256, pdf_page, printed_page, evidence_class,
  review_status, boundary.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

DEFAULT_MANIFEST_FILES: tuple[str, ...] = (
    "project_manifests/source_catalog_stage3c.json",
    "project_manifests/stage2b_case_study_candidates.json",
    "project_manifests/stage2c_extra_candidates.json",
    "project_manifests/stage2d_table3_candidates.json",
    "project_manifests/stage3b_catalogue_candidates.json",
    "project_manifests/stage3c_drive_candidates.json",
    "project_manifests/methodology_candidates.json",
    "project_manifests/ENGINEER_DECISION_LOG.md",
    "project_manifests/G180_T3_MODEL_WALKTHROUGH.md",
)

_TOKEN_RE = re.compile(r"[a-zA-Z0-9_.\u0621-\u064A\u0660-\u0669]+")
_ARABIC_DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670\u0640]")

STOP_WORDS: frozenset[str] = frozenset(
    {
        # English stop words and generic framing
        "what", "is", "are", "was", "were", "the", "in", "of", "for", "to",
        "on", "at", "by", "with", "from", "an", "do", "does", "did", "can",
        "will", "how", "much", "many", "which", "where", "when", "who",
        "this", "that", "these", "those", "our", "my", "your", "its", "and",
        "or", "be", "been", "has", "have", "had", "case", "study", "report",
        "project", "value", "values", "data", "used", "use", "uses", "tell",
        "me", "give", "show", "explain", "about", "there", "their", "they",
        "it", "as", "into", "per", "between",
        # Arabic stop words and generic framing (normalized forms)
        "ما", "هي", "هو", "في", "من", "عن", "علي", "الي", "هل", "كم", "كيف",
        "اين", "متي", "التي", "الذي", "هذه", "هذا", "ذلك", "تلك", "دراسه",
        "حاله", "مشروع", "تقرير", "قيمه", "قيم", "بيانات", "تستخدم", "مستخدمه",
        "ماهي", "لدي", "عند", "مع", "او", "ان", "تم", "كان", "تكون", "يكون",
    }
)

# Plain bilingual synonym & canonicalization map (normalized Arabic & English -> canonical English tokens)
DOMAIN_PHRASE_SYNONYMS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("empty car", ("empty", "car", "mass")),
    ("كتله الكابينه", ("empty", "car", "mass")),
    ("وزن الكابينه", ("empty", "car", "mass")),
    ("كابينه فارغه", ("empty", "car", "mass")),
    ("ثقل موازن", ("counterweight", "mass")),
    ("ثقل الموازنه", ("counterweight", "mass")),
    ("معامل التوازن", ("balance", "factor")),
    ("balance factor", ("balance", "factor")),
    ("مقاومه فرمله", ("braking", "resistor")),
    ("مقاومه كبح", ("braking", "resistor")),
    ("braking resistor", ("braking", "resistor")),
    ("dc link", ("dc", "link")),
    ("dc-link", ("dc", "link")),
    ("مكثف فائق", ("supercapacitor",)),
    ("كفاءه العمود", ("shaft", "efficiency")),
    ("كفاءه البئر", ("shaft", "efficiency")),
    ("shaft efficiency", ("shaft", "efficiency")),
    ("peak regen", ("peak", "regenerative", "power")),
    ("ذروه التوليد", ("peak", "regenerative", "power")),
    ("اقصي قدره توليد", ("peak", "regenerative", "power")),
)

DOMAIN_TOKEN_SYNONYMS: dict[str, tuple[str, ...]] = {
    # Speed
    "speed": ("speed",),
    "سرعه": ("speed",),
    # Car / cabin
    "car": ("car",),
    "cabin": ("car",),
    "كابينه": ("car",),
    "عربه": ("car",),
    # Payload
    "payload": ("payload", "load"),
    "حموله": ("payload", "load"),
    # Mass / weight
    "mass": ("mass", "weight"),
    "weight": ("mass", "weight"),
    "كتله": ("mass", "weight"),
    "وزن": ("mass", "weight"),
    "فارغه": ("empty",),
    "empty": ("empty",),
    # Counterweight & balance
    "counterweight": ("counterweight",),
    "موازن": ("counterweight",),
    "موازنه": ("counterweight",),
    "ثقل": ("counterweight",),
    "balance": ("balance",),
    "توازن": ("balance",),
    # Roping
    "roping": ("roping", "suspension"),
    "suspension": ("roping", "suspension"),
    "حبال": ("roping",),
    "تعليق": ("roping", "suspension"),
    # Regeneration / stored / returned / saving
    "regeneration": ("regeneration", "regen"),
    "regenerative": ("regeneration", "regen"),
    "regen": ("regeneration", "regen"),
    "استرداد": ("regeneration", "regen"),
    "توليد": ("regeneration", "regen"),
    "استرجاع": ("regeneration", "regen"),
    "stored": ("stored",),
    "مخزن": ("stored",),
    "مخزنه": ("stored",),
    "returned": ("returned",),
    "مرجع": ("returned",),
    "مرجعه": ("returned",),
    "saving": ("saving",),
    "savings": ("saving",),
    "توفير": ("saving",),
    # Battery / supercapacitor
    "battery": ("battery",),
    "بطاريه": ("battery",),
    "supercapacitor": ("supercapacitor",),
    "مكثف": ("supercapacitor",),
    "فائق": ("supercapacitor",),
    # Drive / brake / resistor
    "drive": ("drive", "altivar"),
    "درايف": ("drive", "altivar"),
    "مغير": ("drive", "altivar"),
    "انفرتر": ("drive", "altivar"),
    "brake": ("brake", "braking"),
    "braking": ("brake", "braking"),
    "فرمله": ("brake", "braking"),
    "كبح": ("brake", "braking"),
    "resistor": ("resistor",),
    "مقاومه": ("resistor",),
    # Efficiency & shaft
    "efficiency": ("efficiency",),
    "كفاءه": ("efficiency",),
    "shaft": ("shaft",),
    "عمود": ("shaft",),
    "بئر": ("shaft",),
    # Motor / machine / torque / power / poles / sheave
    "motor": ("motor", "machine"),
    "machine": ("motor", "machine"),
    "ماكينه": ("motor", "machine"),
    "محرك": ("motor", "machine"),
    "torque": ("torque",),
    "عزم": ("torque",),
    "power": ("power",),
    "قدره": ("power",),
    "peak": ("peak",),
    "ذروه": ("peak",),
    "poles": ("poles",),
    "اقطاب": ("poles",),
    "sheave": ("sheave",),
    "بكره": ("sheave",),
    "طاره": ("sheave",),
    # Boundary & DC link
    "boundary": ("boundary",),
    "حد": ("boundary",),
    "حدود": ("boundary",),
    "رابط": ("dc", "link"),
    "link": ("link",),
    "dc": ("dc",),
}


def normalize_arabic_text(text: str) -> str:
    """Light Arabic normalization: strip diacritics, normalize alef/ta-marbuta/ya."""
    s = _ARABIC_DIACRITICS_RE.sub("", text)
    s = s.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ٱ", "ا")
    s = s.replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    return s


def _strip_arabic_article(token: str) -> str:
    for prefix in ("وال", "بال", "كال", "فال", "ال", "لل"):
        if token.startswith(prefix) and len(token) - len(prefix) >= 2:
            return token[len(prefix):]
    return token


def _tokenize(text: str, *, expand_synonyms: bool = False, drop_stop_words: bool = True) -> set[str]:
    norm = normalize_arabic_text(text).lower()
    out: set[str] = set()

    if expand_synonyms:
        for phrase, canon in DOMAIN_PHRASE_SYNONYMS:
            if phrase in norm:
                out.update(canon)

    for raw_tok in _TOKEN_RE.findall(norm):
        tok = raw_tok.strip(".")
        if len(tok) < 2:
            continue
        if any("\u0600" <= ch <= "\u06FF" for ch in tok):
            tok = _strip_arabic_article(tok)
        if drop_stop_words and tok in STOP_WORDS:
            continue
        if expand_synonyms and tok in DOMAIN_TOKEN_SYNONYMS:
            out.update(DOMAIN_TOKEN_SYNONYMS[tok])
        else:
            out.add(tok)
    return out


@dataclass(frozen=True)
class KnowledgeItem:
    item_id: str
    scope: str
    label: str
    text: str
    source_file: str
    sha256: str
    pdf_page: int | None
    printed_page: str
    evidence_class: str
    review_status: str
    boundary: str
    value_raw: str = ""
    unit_raw: str = ""
    row_label: str = ""
    table_or_section: str = ""
    tags: tuple[str, ...] = ()

    def citation_compact(self) -> str:
        page_part = (
            f"PDF p{self.pdf_page} (printed {self.printed_page})"
            if self.pdf_page is not None
            else f"section {self.printed_page}"
        )
        return (
            f"{self.source_file}, {page_part}, sha256:{self.sha256[:12]}, "
            f"class={self.evidence_class}, review={self.review_status}, "
            f"boundary={self.boundary}"
        )


def _file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def _safe_evidence_class(raw: str | None) -> str:
    val = (raw or "unknown").strip()
    if val.lower() in {"measured", "datasheet verified", "datasheet_verified"}:
        return "unknown"
    return val or "unknown"


class KnowledgeBase:
    """In-memory read-only structured lookup over project_manifests/."""

    def __init__(self, project_root: str | Path) -> None:
        self.project_root = Path(project_root).resolve(strict=True)
        self._items: list[KnowledgeItem] = []
        self._by_id: dict[str, KnowledgeItem] = {}
        self._decisions: dict[str, KnowledgeItem] = {}
        self._catalog_sources: dict[str, dict] = {}
        self._load_all()

    @property
    def items(self) -> tuple[KnowledgeItem, ...]:
        return tuple(self._items)

    @property
    def catalog_sources(self) -> dict[str, dict]:
        return dict(self._catalog_sources)

    def get_by_id(self, item_id: str) -> KnowledgeItem | None:
        return self._by_id.get(item_id)

    def get_decision(self, dl_id: str) -> KnowledgeItem | None:
        return self._decisions.get(dl_id.upper())

    def list_decisions(self) -> tuple[KnowledgeItem, ...]:
        return tuple(self._decisions.values())

    def search(
        self,
        query: str,
        *,
        scope: str | None = None,
        limit: int = 8,
        min_score: float = 3.0,
    ) -> list[KnowledgeItem]:
        q_tokens = _tokenize(query, expand_synonyms=True, drop_stop_words=True)
        if not q_tokens:
            return []

        query_lower = query.lower()
        explicit_dl = bool(re.search(r"\bdl-\d{2}\b", query_lower))
        wants_catalogue = any(k in query_lower for k in ("catalogue", "catalog", "sassi", "altivar", "كتالوج", "ألبيرتو", "مغير"))

        scored: list[tuple[float, str, KnowledgeItem]] = []
        for item in self._items:
            if scope is not None and item.scope != scope:
                continue

            # Index structured fields separately for precision weighting
            label_tokens = _tokenize(
                f"{item.item_id} {item.label}",
                expand_synonyms=True,
                drop_stop_words=True,
            )
            row_tokens = _tokenize(
                item.row_label,
                expand_synonyms=True,
                drop_stop_words=True,
            )
            meta_tokens = _tokenize(
                f"{item.table_or_section} {item.value_raw} {item.unit_raw} {' '.join(item.tags)}",
                expand_synonyms=True,
                drop_stop_words=True,
            )
            body_tokens = _tokenize(
                item.text,
                expand_synonyms=False,
                drop_stop_words=True,
            )

            label_hits = q_tokens & label_tokens
            row_hits = (q_tokens & row_tokens) - label_hits
            meta_hits = (q_tokens & meta_tokens) - label_hits - row_hits
            body_hits = (q_tokens & body_tokens) - label_hits - row_hits - meta_hits
            all_hits = label_hits | row_hits | meta_hits | body_hits
            if not all_hits:
                continue

            # Require at least one structured (label/row_label/meta) hit unless explicitly querying DL
            if not label_hits and not row_hits and not meta_hits and not explicit_dl:
                continue

            # Compute precision-weighted score with length dampening on long prose bodies
            length_damp = 1.0 / (1.0 + len(body_tokens) / 40.0)
            score = (
                4.0 * len(label_hits)
                + 2.0 * len(row_hits)
                + 1.5 * len(meta_hits)
                + (0.8 * len(body_hits) * length_damp)
            )
            coverage = len(all_hits) / len(q_tokens)
            score += 3.0 * coverage

            # Exact ID match bonus
            if item.item_id.lower() in query_lower:
                score += 10.0

            # Prefer Stage 2B/2C/2D case-study records over manufacturer catalogue records
            # unless the user explicitly asked about the catalogue/drive
            if item.scope == "g180_t3_case_study" and not wants_catalogue:
                score += 3.0
            elif item.scope.startswith("manufacturer_catalogue") and wants_catalogue:
                score += 3.0

            # Dampen long decision-log prose unless the query explicitly references DL-xx
            if item.scope == "decision_log" and not explicit_dl:
                score *= 0.65

            if score >= min_score:
                scored.append((score, item.item_id, item))

        scored.sort(key=lambda tup: (-tup[0], tup[1]))
        return [item for _, _, item in scored[:limit]]

    def _add(self, item: KnowledgeItem) -> None:
        self._items.append(item)
        self._by_id[item.item_id] = item

    def _load_all(self) -> None:
        self._load_catalog(self.project_root / "project_manifests" / "source_catalog_stage3c.json")
        self._load_candidate_file(
            self.project_root / "project_manifests" / "stage2b_case_study_candidates.json",
            default_scope="g180_t3_case_study",
        )
        self._load_candidate_file(
            self.project_root / "project_manifests" / "stage2c_extra_candidates.json",
            default_scope="g180_t3_case_study",
        )
        self._load_candidate_file(
            self.project_root / "project_manifests" / "stage2d_table3_candidates.json",
            default_scope="g180_t3_case_study",
        )
        self._load_candidate_file(
            self.project_root / "project_manifests" / "stage3b_catalogue_candidates.json",
            default_scope="manufacturer_catalogue_g180_t3",
        )
        self._load_candidate_file(
            self.project_root / "project_manifests" / "stage3c_drive_candidates.json",
            default_scope="manufacturer_catalogue_altivar71",
        )
        self._load_methodology(self.project_root / "project_manifests" / "methodology_candidates.json")
        self._load_decision_log(self.project_root / "project_manifests" / "ENGINEER_DECISION_LOG.md")
        self._load_walkthrough(self.project_root / "project_manifests" / "G180_T3_MODEL_WALKTHROUGH.md")

    def _load_catalog(self, path: Path) -> None:
        data = json.loads(path.read_text(encoding="utf-8"))
        for src in data.get("sources", []):
            sid = src["source_id"]
            self._catalog_sources[sid] = src
            latest = src["versions"][-1] if src.get("versions") else {}
            proc = src["processing_history"][-1] if src.get("processing_history") else {}
            self._add(
                KnowledgeItem(
                    item_id=f"catalog:{sid}",
                    scope=src.get("scope", "unknown"),
                    label=src.get("title", sid),
                    text=(
                        f"{src.get('title', '')}; class={src.get('source_class', 'unknown')}; "
                        f"revision={src.get('revision', 'unknown')}; "
                        f"reason={proc.get('reason', '')}"
                    ),
                    source_file=src.get("project_relative_path", "unknown"),
                    sha256=latest.get("sha256", "unknown"),
                    pdf_page=None,
                    printed_page="catalog-entry",
                    evidence_class="unknown",
                    review_status=proc.get("text_review_status", src.get("metadata_review_status", "pending")),
                    boundary="not stated",
                    tags=("catalog", sid, str(src.get("source_class", ""))),
                )
            )

    def _load_candidate_file(self, path: Path, *, default_scope: str) -> None:
        data = json.loads(path.read_text(encoding="utf-8"))
        file_sha = data.get("sha256", "unknown")
        file_src = data.get("source_file", path.relative_to(self.project_root).as_posix())
        for c in data.get("candidates", []):
            cid = str(c["candidate_id"])
            val_raw = str(c.get("value_raw", ""))
            unit_raw = str(c.get("unit_raw", ""))
            row_label = str(c.get("row_label", ""))
            table_or_section = str(c.get("table_or_section", ""))
            extra = (
                c.get("rated_condition_wording")
                or c.get("rating_conditions_printed")
                or table_or_section
                or ""
            )
            notes = str(c.get("notes", ""))
            sel = str(c.get("selection_status", ""))
            text_parts = [f"{c.get('label', cid)}: {val_raw} {unit_raw}".strip()]
            if row_label:
                text_parts.append(f"Row: {row_label}")
            if sel:
                text_parts.append(f"Selection: {sel}")
            if extra:
                text_parts.append(f"Context: {extra}")
            if notes:
                text_parts.append(f"Notes: {notes}")

            pdf_p = c.get("pdf_page")
            pdf_page_int = int(pdf_p) if isinstance(pdf_p, int) else None
            printed_p = str(c.get("printed_page", "not stated"))
            boundary = str(c.get("boundary_stated", "not stated")) or "not stated"

            extra_tags: list[str] = [default_scope, str(c.get("model", "")), str(c.get("drive_reference", ""))]
            if cid in {"t2-speed", "t2-cruise-speed"}:
                extra_tags.append("car")

            self._add(
                KnowledgeItem(
                    item_id=cid,
                    scope=default_scope,
                    label=str(c.get("label", cid)),
                    text=" | ".join(text_parts),
                    source_file=str(c.get("source_file", file_src)),
                    sha256=str(c.get("sha256", file_sha)),
                    pdf_page=pdf_page_int,
                    printed_page=printed_p,
                    evidence_class=_safe_evidence_class(c.get("evidence_class_proposed")),
                    review_status=str(c.get("review_status", "unreviewed")),
                    boundary=boundary,
                    value_raw=val_raw,
                    unit_raw=unit_raw,
                    row_label=row_label,
                    table_or_section=table_or_section,
                    tags=tuple(extra_tags),
                )
            )

    def _load_methodology(self, path: Path) -> None:
        data = json.loads(path.read_text(encoding="utf-8"))
        src = str(data.get("source_file", "project_sources/Math Model/Braking_Bad_Methodology & Problem Formulation.pdf"))
        sha = str(data.get("sha256", "unknown"))
        for idx, st in enumerate(data.get("statements", []), start=1):
            pages = st.get("pages") or []
            first_page = int(pages[0]) if pages and isinstance(pages[0], int) else None
            self._add(
                KnowledgeItem(
                    item_id=f"meth-stmt-{idx:02d}",
                    scope="general_methodology",
                    label=str(st.get("topic", f"methodology statement {idx}")),
                    text=str(st.get("excerpt_or_status", "")),
                    source_file=src,
                    sha256=sha,
                    pdf_page=first_page,
                    printed_page=str(first_page) if first_page is not None else "not stated",
                    evidence_class="assumed",
                    review_status=str(st.get("review_status", "unreviewed")),
                    boundary="motor/inverter output toward DC link (methodology scope)",
                    tags=("methodology", "general_methodology"),
                )
            )

    def _load_decision_log(self, path: Path) -> None:
        rel = path.relative_to(self.project_root).as_posix()
        sha = _file_sha256(path)
        content = path.read_text(encoding="utf-8")

        dl_matches = list(re.finditer(r"^### (DL-\d+)\s+[—-]\s+(.+)$", content, re.MULTILINE))
        for i, m in enumerate(dl_matches):
            dl_id = m.group(1).upper()
            title = m.group(2).strip()
            start = m.end()
            end = dl_matches[i + 1].start() if i + 1 < len(dl_matches) else content.find("\n## Verified Consistent", start)
            if end == -1:
                end = len(content)
            body = content[start:end].strip()
            item = KnowledgeItem(
                item_id=dl_id,
                scope="decision_log",
                label=f"{dl_id}: {title}",
                text=body,
                source_file=rel,
                sha256=sha,
                pdf_page=None,
                printed_page=dl_id,
                evidence_class="unknown",
                review_status="unresolved",
                boundary="unresolved (see decision log)" if dl_id == "DL-01" else "not stated",
                tags=("decision_log", dl_id, "unresolved"),
            )
            self._add(item)
            self._decisions[dl_id] = item

        pds_idx = content.find("## Project data status")
        if pds_idx != -1:
            pds_body = content[pds_idx:].strip()
            self._add(
                KnowledgeItem(
                    item_id="PROJECT_DATA_STATUS",
                    scope="project_status",
                    label="Project data status (supervisor reply, 2026-12-09)",
                    text=pds_body,
                    source_file=rel,
                    sha256=sha,
                    pdf_page=None,
                    printed_page="Project data status",
                    evidence_class="assumed",
                    review_status="recorded",
                    boundary="not stated",
                    tags=("measured", "project_data_status", "assumption"),
                )
            )

    def _load_walkthrough(self, path: Path) -> None:
        rel = path.relative_to(self.project_root).as_posix()
        sha = _file_sha256(path)
        content = path.read_text(encoding="utf-8")
        self._add(
            KnowledgeItem(
                item_id="G180_T3_MODEL_WALKTHROUGH",
                scope="g180_t3_case_study",
                label="G-180 T3 Model Walkthrough (Eqs. 86-95)",
                text=content[:3000],
                source_file=rel,
                sha256=sha,
                pdf_page=None,
                printed_page="walkthrough",
                evidence_class="calculated/model output",
                review_status="unreviewed",
                boundary="drive DC link (as stated by the report; not independently verified)",
                tags=("walkthrough", "equations", "0.161", "phase"),
            )
        )


def wrap_untrusted_evidence(items: Sequence[KnowledgeItem]) -> str:
    """Wrap retrieved document text in explicit untrusted-data delimiters."""
    blocks: list[str] = []
    for item in items:
        safe_text = item.text.replace("</retrieved_evidence>", "[/retrieved_evidence]")
        page_attrs = (
            f'pdf_page="{item.pdf_page}" printed_page="{item.printed_page}"'
            if item.pdf_page is not None
            else f'section="{item.printed_page}"'
        )
        blocks.append(
            f'<retrieved_evidence id="{item.item_id}" source="{item.source_file}" '
            f'sha256="{item.sha256}" {page_attrs} '
            f'evidence_class="{item.evidence_class}" '
            f'review_status="{item.review_status}" boundary="{item.boundary}">\n'
            f"{safe_text}\n"
            "</retrieved_evidence>"
        )
    return "\n\n".join(blocks)
