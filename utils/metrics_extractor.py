"""Regex-based financial metrics extraction from report text."""

from __future__ import annotations

import re
from typing import Any

import pandas as pd


def _collect(pattern: str, text: str, flags: int = re.IGNORECASE) -> list[str]:
    return [m.group(0).strip() for m in re.finditer(pattern, text, flags)]


def extract_metrics(full_text: str) -> dict[str, Any]:
    """Extract revenue, profit, EPS, growth, and ratios via regex."""
    metrics: dict[str, Any] = {
        "revenue": [],
        "net_income": [],
        "eps": [],
        "growth": [],
        "ratios": [],
    }

    # Revenue — $394.3 billion, revenue of $383.3B, etc.
    revenue_patterns = [
        r"(?:total\s+)?(?:net\s+)?sales(?:\s+and\s+revenue)?[:\s]+\$[\d,.]+\s*(?:billion|million|B|M)\b",
        r"revenue(?:\s+of)?[:\s]+\$[\d,.]+\s*(?:billion|million|B|M)\b",
        r"\$[\d,.]+\s*(?:billion|million)\s+in\s+(?:total\s+)?(?:net\s+)?sales",
        r"Net sales\s+\$[\d,.]+",
    ]
    for pat in revenue_patterns:
        metrics["revenue"].extend(_collect(pat, full_text))

    # Net income / profit
    income_patterns = [
        r"net\s+income[:\s]+\$[\d,.]+\s*(?:billion|million|B|M)?",
        r"net\s+income\s+of\s+\$[\d,.]+\s*(?:billion|million|B|M)?",
        r"profit(?:\s+of)?[:\s]+\$[\d,.]+\s*(?:billion|million|B|M)?",
        r"\$[\d,.]+\s*(?:billion|million)\s+net\s+income",
    ]
    for pat in income_patterns:
        metrics["net_income"].extend(_collect(pat, full_text))

    # EPS
    eps_patterns = [
        r"(?:diluted\s+)?(?:earnings\s+per\s+share|EPS)[:\s]+\$[\d.]+",
        r"\$[\d.]+\s+(?:diluted\s+)?(?:earnings\s+per\s+share|EPS)",
        r"EPS[:\s]+\$[\d.]+",
    ]
    for pat in eps_patterns:
        metrics["eps"].extend(_collect(pat, full_text))

    # YoY growth
    growth_patterns = [
        r"\d+(?:\.\d+)?%\s+(?:year[- ]over[- ]year|YoY|y/y)\s+(?:growth|increase|decline|decrease)",
        r"(?:increased|decreased|grew|declined)\s+\d+(?:\.\d+)?%\s+(?:year[- ]over[- ]year|YoY|y/y)",
        r"(?:year[- ]over[- ]year|YoY)\s+(?:growth|change)\s+of\s+\d+(?:\.\d+)?%",
        r"\d+(?:\.\d+)?%\s+(?:increase|decrease|growth)\s+from\s+(?:the\s+)?prior\s+year",
    ]
    for pat in growth_patterns:
        metrics["growth"].extend(_collect(pat, full_text))

    # Ratios
    ratio_patterns = [
        r"(?:gross|operating|net)\s+margin[:\s]+\d+(?:\.\d+)?%",
        r"(?:P/E|price[- ]to[- ]earnings)\s+ratio[:\s]+\d+(?:\.\d+)?",
        r"debt[- ]to[- ]equity[:\s]+\d+(?:\.\d+)?",
        r"return\s+on\s+equity[:\s]+\d+(?:\.\d+)?%",
        r"current\s+ratio[:\s]+\d+(?:\.\d+)?",
    ]
    for pat in ratio_patterns:
        metrics["ratios"].extend(_collect(pat, full_text))

    # Deduplicate while preserving order
    for key in metrics:
        seen: set[str] = set()
        unique = []
        for item in metrics[key]:
            norm = item.lower()
            if norm not in seen:
                seen.add(norm)
                unique.append(item)
        metrics[key] = unique[:10]

    return metrics


def metrics_to_dataframe(metrics: dict[str, Any]) -> pd.DataFrame:
    """Flatten metrics dict into a display table."""
    rows = []
    labels = {
        "revenue": "Revenue",
        "net_income": "Net Income / Profit",
        "eps": "Earnings Per Share (EPS)",
        "growth": "YoY Growth",
        "ratios": "Financial Ratios",
    }
    for key, label in labels.items():
        values = metrics.get(key, [])
        if values:
            for i, v in enumerate(values):
                rows.append({"Category": label if i == 0 else "", "Extracted Value": v})
        else:
            rows.append({"Category": label, "Extracted Value": "— Not found in document —"})

    return pd.DataFrame(rows)


def parse_dollar_value(text: str) -> float | None:
    """Parse first dollar amount in a string to billions (normalized)."""
    m = re.search(r"\$([\d,.]+)\s*(billion|million|B|M)?", text, re.I)
    if not m:
        return None
    val = float(m.group(1).replace(",", ""))
    unit = (m.group(2) or "billion").lower()
    if unit in ("million", "m"):
        return val / 1000.0
    return val


def compare_documents_metrics(metrics_a: dict[str, Any], metrics_b: dict[str, Any]) -> pd.DataFrame:
    """Build side-by-side comparison of first found metric per category."""
    categories = ["revenue", "net_income", "eps"]
    labels = {"revenue": "Revenue", "net_income": "Net Income", "eps": "EPS"}
    rows = []

    for cat in categories:
        va = metrics_a.get(cat, [""])[0] if metrics_a.get(cat) else ""
        vb = metrics_b.get(cat, [""])[0] if metrics_b.get(cat) else ""
        num_a = parse_dollar_value(va) if va else None
        num_b = parse_dollar_value(vb) if vb else None
        delta = None
        if num_a is not None and num_b is not None and num_b != 0:
            delta = ((num_a - num_b) / abs(num_b)) * 100

        rows.append(
            {
                "Metric": labels[cat],
                "Document A": va or "N/A",
                "Document B": vb or "N/A",
                "Δ % (A vs B)": f"{delta:+.1f}%" if delta is not None else "N/A",
            }
        )

    return pd.DataFrame(rows)
