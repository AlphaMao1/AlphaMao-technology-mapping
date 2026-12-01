"""Multi-source academic & institutional lineage lookup for Technology Mapping.

Complements `wikidata_client.py` (doctoral advisor P184) with OpenAlex REST API
queries for contemporary scholars, national research institutes, co-authorship
verification, and citation impact — especially valuable for engineering and
Chinese deep-tech lineages where Wikidata P184 coverage is sparse.

Preserves strict status semantics (`found | not_found | network_error | http_error | invalid_response`)
so callers never conflate "no record in database" with network/transport errors.
"""

from __future__ import annotations

import hashlib
import json
import logging
import time
from collections import OrderedDict
from typing import Any

import requests

import wikidata_client

logger = logging.getLogger(__name__)

OPENALEX_BASE = "https://api.openalex.org"
USER_AGENT = "TechMapping-Skill/3.0 (technology-mapping; mailto:research@local.invalid)"
REQUEST_DELAY = 0.35
MAX_RETRIES = 3
CACHE_MAX_SIZE = 256

_last_request_time = 0.0
_cache: OrderedDict[str, dict[str, Any]] = OrderedDict()


def _cache_key(endpoint: str, params: dict[str, Any]) -> str:
    raw = endpoint + "?" + json.dumps(params, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _cache_put(key: str, value: dict[str, Any]) -> None:
    _cache[key] = value
    while len(_cache) > CACHE_MAX_SIZE:
        _cache.popitem(last=False)


def _openalex_get_status(
    endpoint: str,
    params: dict[str, Any],
    *,
    use_cache: bool = True,
) -> dict[str, Any]:
    """Perform a polite GET against OpenAlex with explicit transport/status semantics."""
    global _last_request_time

    key = _cache_key(endpoint, params)
    if use_cache and key in _cache:
        cached = dict(_cache[key])
        cached["attempts"] = 0
        return cached

    url = f"{OPENALEX_BASE}/{endpoint.lstrip('/')}"
    for attempt in range(MAX_RETRIES):
        elapsed = time.time() - _last_request_time
        if elapsed < REQUEST_DELAY:
            time.sleep(REQUEST_DELAY - elapsed)
        try:
            resp = requests.get(
                url,
                params=params,
                headers={"User-Agent": USER_AGENT},
                timeout=20,
            )
            _last_request_time = time.time()

            if resp.status_code == 200:
                try:
                    payload = resp.json()
                except (ValueError, json.JSONDecodeError) as exc:
                    return {
                        "status": "invalid_response",
                        "payload": None,
                        "error": f"OpenAlex returned invalid JSON: {exc}",
                        "http_status": 200,
                        "attempts": attempt + 1,
                    }
                if not isinstance(payload, dict):
                    return {
                        "status": "invalid_response",
                        "payload": None,
                        "error": "OpenAlex JSON root is not an object",
                        "http_status": 200,
                        "attempts": attempt + 1,
                    }
                out = {
                    "status": "found",
                    "payload": payload,
                    "error": "",
                    "http_status": 200,
                    "attempts": attempt + 1,
                }
                if use_cache:
                    _cache_put(key, out)
                return out

            if resp.status_code == 404:
                return {
                    "status": "not_found",
                    "payload": None,
                    "error": "",
                    "http_status": 404,
                    "attempts": attempt + 1,
                }

            if resp.status_code in (429, 503) and attempt < MAX_RETRIES - 1:
                time.sleep(2 ** (attempt + 1))
                continue

            return {
                "status": "network_error" if resp.status_code in (429, 503) else "http_error",
                "payload": None,
                "error": f"OpenAlex HTTP {resp.status_code}",
                "http_status": resp.status_code,
                "attempts": attempt + 1,
            }
        except requests.exceptions.Timeout:
            if attempt < MAX_RETRIES - 1:
                time.sleep(2 ** (attempt + 1))
                continue
            return {
                "status": "network_error",
                "payload": None,
                "error": "OpenAlex request timed out after retries",
                "http_status": None,
                "attempts": attempt + 1,
            }
        except requests.exceptions.RequestException as exc:
            return {
                "status": "network_error",
                "payload": None,
                "error": f"OpenAlex network error: {exc}",
                "http_status": None,
                "attempts": attempt + 1,
            }

    return {
        "status": "network_error",
        "payload": None,
        "error": "OpenAlex retries exhausted",
        "http_status": None,
        "attempts": MAX_RETRIES,
    }


def query_openalex_author_status(
    person_name: str,
    *,
    institution_hint: str | None = None,
    topic_hint: str | None = None,
    limit: int = 5,
    use_cache: bool = True,
) -> dict[str, Any]:
    """Search OpenAlex authors with optional institution/topic disambiguation."""
    res = _openalex_get_status(
        "authors",
        {"search": person_name, "per-page": max(1, min(limit, 25))},
        use_cache=use_cache,
    )
    if res["status"] != "found":
        return {
            "status": res["status"],
            "records": [],
            "error": res["error"],
            "http_status": res["http_status"],
            "attempts": res["attempts"],
        }

    results = (res["payload"] or {}).get("results")
    if not isinstance(results, list):
        return {
            "status": "invalid_response",
            "records": [],
            "error": "OpenAlex authors response missing results list",
            "http_status": res["http_status"],
            "attempts": res["attempts"],
        }
    if not results:
        return {
            "status": "not_found",
            "records": [],
            "error": "",
            "http_status": 200,
            "attempts": res["attempts"],
        }

    inst_kw = (institution_hint or "").strip().casefold()
    topic_kw = (topic_hint or "").strip().casefold()

    parsed: list[tuple[int, dict[str, Any]]] = []
    for item in results:
        if not isinstance(item, dict):
            continue
        affs = []
        for aff in item.get("affiliations") or []:
            inst = (aff or {}).get("institution") or {}
            dn = inst.get("display_name")
            if dn:
                affs.append(dn)
        last_insts = [
            inst.get("display_name")
            for inst in (item.get("last_known_institutions") or [])
            if isinstance(inst, dict) and inst.get("display_name")
        ]
        all_insts = list(dict.fromkeys(last_insts + affs))
        topics = [
            t.get("display_name")
            for t in (item.get("topics") or [])[:5]
            if isinstance(t, dict) and t.get("display_name")
        ]
        summary = item.get("summary_stats") or {}

        score = 0
        if inst_kw and any(inst_kw in s.casefold() for s in all_insts):
            score += 4
        if topic_kw and any(topic_kw in t.casefold() for t in topics):
            score += 3

        record = {
            "openalex_id": item.get("id", ""),
            "display_name": item.get("display_name", ""),
            "orcid": item.get("orcid"),
            "works_count": item.get("works_count", 0),
            "cited_by_count": item.get("cited_by_count", 0),
            "h_index": summary.get("h_index", 0),
            "institutions": all_insts[:6],
            "top_topics": topics,
        }
        parsed.append((score, record))

    parsed.sort(key=lambda pair: (pair[0], pair[1].get("cited_by_count", 0)), reverse=True)
    records = [r for _, r in parsed]
    return {
        "status": "found" if records else "not_found",
        "records": records,
        "error": "",
        "http_status": 200,
        "attempts": res["attempts"],
    }


def unified_person_lookup(
    person_name: str,
    *,
    institution_hint: str | None = None,
    topic_hint: str | None = None,
) -> dict[str, Any]:
    """Run Wikidata P184 advisor check + OpenAlex author profile check side by side."""
    wd_advisor = wikidata_client.query_doctoral_advisor_status(person_name)
    oa_author = query_openalex_author_status(
        person_name,
        institution_hint=institution_hint,
        topic_hint=topic_hint,
    )
    return {
        "query": person_name,
        "wikidata_advisor": wd_advisor,
        "openalex_author": oa_author,
    }


if __name__ == "__main__":
    import argparse
    import sys

    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Unified Wikidata + OpenAlex scholar lookup.")
    parser.add_argument("name", help="Scholar name (Chinese or English)")
    parser.add_argument("--inst", default=None, help="Optional institution keyword for disambiguation")
    parser.add_argument("--topic", default=None, help="Optional topic keyword for disambiguation")
    args = parser.parse_args()
    print(
        json.dumps(
            unified_person_lookup(args.name, institution_hint=args.inst, topic_hint=args.topic),
            ensure_ascii=False,
            indent=2,
        )
    )
