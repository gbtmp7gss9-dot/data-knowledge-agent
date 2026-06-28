from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


def read_table(path: str | Path) -> pd.DataFrame:
    p = Path(path)
    if p.suffix.lower() in [".xlsx", ".xls"]:
        return pd.read_excel(p)
    return pd.read_csv(p)


def read_json(path: str | Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def words(text: str) -> list[str]:
    return re.findall(r"[\u4e00-\u9fff]+|[a-zA-Z0-9_]+", str(text).lower())


def simple_embedding(text: str, dim: int = 96) -> np.ndarray:
    vec = np.zeros(dim, dtype=float)
    for token in words(text):
        vec[hash(token) % dim] += 1.0
    norm = np.linalg.norm(vec)
    return vec / norm if norm else vec


def cosine(a: np.ndarray, b: np.ndarray) -> float:
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    return float(np.dot(a, b) / denom) if denom else 0.0


class LLMClient:
    """大模型接入口。

    默认不调用外部 API。你可以在这里接入 OpenAI-compatible 服务：
    LLM_PROVIDER、LLM_BASE_URL、LLM_API_KEY、LLM_MODEL。
    """

    def __init__(self):
        self.provider = os.getenv("LLM_PROVIDER", "offline")
        self.base_url = os.getenv("LLM_BASE_URL", "")
        self.api_key = os.getenv("LLM_API_KEY", "")
        self.model = os.getenv("LLM_MODEL", "")

    def complete(self, system: str, user: str) -> str:
        if self.provider == "offline":
            return "LLM 未配置：当前使用离线规则引擎与样例数据生成分析。"
        return f"已预留 {self.provider}/{self.model} 接入口，请在 shared_runtime.py 中补充 HTTP 调用。"


def report(title: str, summary: str, metrics: dict[str, Any], findings: list[str], recommendations: list[str], artifacts: list[str] | None = None) -> dict[str, Any]:
    return {
        "title": title,
        "summary": summary,
        "metrics": metrics,
        "findings": findings,
        "recommendations": recommendations,
        "artifacts": artifacts or [],
    }
