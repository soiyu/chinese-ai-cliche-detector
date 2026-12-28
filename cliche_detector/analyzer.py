"""Core analyzer: Chinese AI cliché scanning + Sentence-Length ECG (burstiness) + report rendering."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import html as html_lib
import math
import re
from typing import Any, Dict, List

from .rules import get_rules_for_scene

_MD_DECOR_RE = re.compile(r"^(?:#{1,6}\s+|>\s*|[-*+]\s+|\d+[.、]\s+)")
_MD_INLINE_RE = re.compile(r"[*_`~]")
_SENT_SPLIT_RE = re.compile(r"[。！？!?；;…\n]+")
_NON_WS_RE = re.compile(r"\S")
_SPARK_BLOCKS = "▁▂▃▄▅▆▇█"


@dataclass
class ClicheHit:
    category: str
    tip: str
    count: int
    samples: List[str] = field(default_factory=list)


@dataclass
class SentenceECG:
    sentence_count: int
    avg_len: float
    std_len: float
    cv: float  # coefficient of variation (std / avg); lower = flatter / more robotic
    uniform_run_max: int
    lengths: List[int]
    sparkline: str
    rhythm_label: str
    rhythm_tip: str


@dataclass
class ParagraphResult:
    index: int
    text: str
    char_count: int
    risk_score: float
    level: str  # "human" | "suspected" | "high_ai"
    label: str
    matched_phrases: List[str] = field(default_factory=list)
    categories: List[str] = field(default_factory=list)


@dataclass
class AnalyzeResult:
    scene: str
    total_chars: int
    paragraph_count: int
    overall_score: float
    verdict_level: str  # "human" | "suspected" | "high_ai"
    verdict_title: str
    verdict_summary: str
    cliche_count: int
    cliche_hits: List[ClicheHit]
    ecg: SentenceECG
    paragraphs: List[ParagraphResult]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _strip_gzh_markup(text: str) -> str:
    lines: List[str] = []
    for raw in text.splitlines():
        line = _MD_DECOR_RE.sub("", raw.strip())
        line = _MD_INLINE_RE.sub("", line)
        if line:
            lines.append(line)
    return "\n".join(lines)


def _compute_sentence_ecg(text: str, scene: str) -> SentenceECG:
    clean = _strip_gzh_markup(text) if scene == "gzh" else text
    raw_parts = [p.strip() for p in _SENT_SPLIT_RE.split(clean) if p.strip()]
    lengths = [len(_NON_WS_RE.findall(p)) for p in raw_parts]
    lengths = [n for n in lengths if n >= 3]
    if not lengths:
        return SentenceECG(
            sentence_count=0,
            avg_len=0.0,
            std_len=0.0,
            cv=0.0,
            uniform_run_max=0,
            lengths=[],
            sparkline="",
            rhythm_label="样本偏短",
            rhythm_tip="有效句子过少，建议粘贴 200 字以上完整片段以评估句长波动。",
        )

    n = len(lengths)
    avg = sum(lengths) / n
    var = sum((x - avg) ** 2 for x in lengths) / n
    std = math.sqrt(var)
    cv = (std / avg) if avg > 0 else 0.0

    # Longest consecutive run of near-equal sentence lengths (within +/- 5 chars)
    run = 1
    max_run = 1
    for i in range(1, n):
        if abs(lengths[i] - lengths[i - 1]) <= 5 and lengths[i] >= 12:
            run += 1
            if run > max_run:
                max_run = run
        else:
            run = 1

    hi = max(lengths)
    lo = min(lengths)
    span = max(1, hi - lo)
    spark = "".join(
        _SPARK_BLOCKS[min(len(_SPARK_BLOCKS) - 1, int((x - lo) / span * (len(_SPARK_BLOCKS) - 1)))]
        for x in lengths[:40]
    )

    if n >= 5 and (cv < 0.28 or max_run >= 5):
        label = "平直偏机械（心电图拉平）"
        tip = (
            f"句长变异系数 CV={cv:.2f}、连续等长句达 {max_run} 句。"
            "人类写作常在 5~8 字短句与 25~40 字长句间急促切换，建议主动打断工整节奏。"
        )
    elif n >= 5 and cv < 0.40:
        label = "节奏略整齐（中度风险）"
        tip = f"句长波动中等（CV={cv:.2f}），可结合标红套话将部分解释长句拆成干脆动作短句。"
    else:
        label = "长短交错自然"
        tip = f"句长波动较接近人类自然语感（CV={cv:.2f}，均值 {avg:.1f} 字/句）。"

    return SentenceECG(
        sentence_count=n,
        avg_len=round(avg, 1),
        std_len=round(std, 1),
        cv=round(cv, 3),
        uniform_run_max=max_run,
        lengths=lengths[:60],
        sparkline=spark,
        rhythm_label=label,
        rhythm_tip=tip,
    )


def analyze_text(text: str, scene: str = "novel") -> AnalyzeResult:
    sc = (scene or "novel").strip().lower()
    if sc not in ("novel", "gzh", "all"):
        sc = "novel"

    rules = get_rules_for_scene(sc)
    raw_paras = [p.strip() for p in re.split(r"\n\s*\n+", text.strip()) if p.strip()]
    if not raw_paras and text.strip():
        raw_paras = [text.strip()]

    total_chars = len(_NON_WS_RE.findall(text))
    ecg = _compute_sentence_ecg(text, sc)

    cat_bucket: Dict[str, ClicheHit] = {}
    para_results: List[ParagraphResult] = []
    total_cliches = 0

    for idx, para in enumerate(raw_paras, start=1):
        eval_para = _strip_gzh_markup(para) if sc == "gzh" else para
        p_chars = len(_NON_WS_RE.findall(eval_para))
        matched: List[str] = []
        cats: List[str] = []
        raw_points = 0.0

        for rule in rules:
            found = [m.group(0) for m in rule.pattern.finditer(eval_para)]
            if not found:
                continue
            total_cliches += len(found)
            raw_points += rule.weight * (1.0 + 0.55 * (len(found) - 1))
            if rule.category not in cats:
                cats.append(rule.category)
            for sample in found:
                if sample not in matched:
                    matched.append(sample)

            hit = cat_bucket.get(rule.category)
            if hit is None:
                hit = ClicheHit(category=rule.category, tip=rule.tip, count=0, samples=[])
                cat_bucket[rule.category] = hit
            hit.count += len(found)
            for sample in found:
                if sample not in hit.samples and len(hit.samples) < 6:
                    hit.samples.append(sample)

        # Length-normalized density boost for dense short paragraphs
        density = (len(matched) / max(1.0, p_chars / 120.0))
        para_score = min(100.0, round(raw_points * 1.15 + density * 9.0, 1))
        if para_score >= 48.0:
            p_level, p_label = "high_ai", "显著 AI 腔"
        elif para_score >= 20.0:
            p_level, p_label = "suspected", "疑似机器味"
        else:
            p_level, p_label = "human", "偏人类语感"

        para_results.append(
            ParagraphResult(
                index=idx,
                text=para,
                char_count=p_chars,
                risk_score=para_score,
                level=p_level,
                label=p_label,
                matched_phrases=matched,
                categories=cats,
            )
        )

    # Combine cliché density + Sentence-Length ECG flatness penalty
    cliche_density_score = min(78.0, (total_cliches / max(1.0, total_chars / 200.0)) * 26.0)
    max_para_score = max((p.risk_score for p in para_results), default=0.0)
    ecg_penalty = 0.0
    if ecg.sentence_count >= 5:
        if ecg.cv < 0.25:
            ecg_penalty = 24.0
        elif ecg.cv < 0.34:
            ecg_penalty = 14.0
        elif ecg.uniform_run_max >= 5:
            ecg_penalty = 12.0

    overall = min(
        100.0,
        round(0.55 * cliche_density_score + 0.30 * max_para_score + ecg_penalty, 1),
    )

    if overall >= 55.0:
        v_level = "high_ai"
        v_title = "AI 腔较明显（建议重点精修）"
        v_summary = (
            f"命中 {total_cliches} 处高频机器套话，且句法节奏偏规整（CV={ecg.cv:.2f}）。"
            "仅做同义词替换往往治标不治本，建议结合标红位置重铸句式，或用深度模型逐段精修。"
        )
    elif overall >= 25.0:
        v_level = "suspected"
        v_title = "局部带机器味（建议针对性润色）"
        v_summary = (
            f"整体尚可读，但命中 {total_cliches} 处典型 AI 过渡壳或情绪标签，建议优先处理标红段落。"
        )
    else:
        v_level = "human"
        v_title = "表面套话较少（偏自然语感）"
        v_summary = (
            "未命中大量高频模板套话。若需排查深层语义节奏与隐性机器指纹，建议用改笔双域深度语义检测复核。"
        )

    sorted_hits = sorted(cat_bucket.values(), key=lambda x: (-x.count, x.category))
    return AnalyzeResult(
        scene=sc,
        total_chars=total_chars,
        paragraph_count=len(para_results),
        overall_score=overall,
        verdict_level=v_level,
        verdict_title=v_title,
        verdict_summary=v_summary,
        cliche_count=total_cliches,
        cliche_hits=sorted_hits,
        ecg=ecg,
        paragraphs=para_results,
    )


def highlight_html(text: str, phrases: List[str]) -> str:
    if not phrases:
        return html_lib.escape(text).replace("\n", "<br>")
    uniq = sorted({p for p in phrases if p}, key=len, reverse=True)
    pat = re.compile("|".join(re.escape(p) for p in uniq))
    out: List[str] = []
    last = 0
    for m in pat.finditer(text):
        if m.start() > last:
            out.append(html_lib.escape(text[last : m.start()]))
        out.append(f'<mark style="background:#ffe0e0;color:#b42318;padding:1px 4px;border-radius:4px;font-weight:600;">{html_lib.escape(m.group(0))}</mark>')
        last = m.end()
    if last < len(text):
        out.append(html_lib.escape(text[last:]))
    return "".join(out).replace("\n", "<br>")


def format_markdown_report(res: AnalyzeResult) -> str:
    lines = [
        f"# 中文 AI 味体检报告（场景：{res.scene}）",
        "",
        f"- **综合风险分**：`{res.overall_score} / 100` — **{res.verdict_title}**",
        f"- **字数 / 段落**：{res.total_chars} 字 / {res.paragraph_count} 段",
        f"- **命中高频 AI 套话**：{res.cliche_count} 处",
        f"- **句长心电图**：`{res.ecg.sparkline or '-'}`（{res.ecg.rhythm_label}，均值 {res.ecg.avg_len} 字，CV={res.ecg.cv}）",
        "",
        f"> {res.verdict_summary}",
        "",
    ]
    if res.cliche_hits:
        lines.extend(["## 命中的高频 AI 套话与修改建议", "", "| 类别 | 次数 | 命中片段 | 改写建议 |", "|---|---:|---|---|"])
        for h in res.cliche_hits:
            samples = "、".join(f"`{s}`" for s in h.samples[:4])
            lines.append(f"| {h.category} | {h.count} | {samples} | {h.tip} |")
        lines.append("")

    lines.extend(["## 逐段定位明细", ""])
    for p in res.paragraphs:
        tag = "🔴" if p.level == "high_ai" else ("🟡" if p.level == "suspected" else "🟢")
        phrases = "、".join(f"`{x}`" for x in p.matched_phrases) if p.matched_phrases else "无高频套话命中"
        lines.append(f"### {tag} 第 {p.index} 段 · {p.label}（风险分 {p.risk_score}）")
        lines.append(f"- 命中：{phrases}")
        lines.append("")
        lines.append(p.text)
        lines.append("")

    lines.extend(
        [
            "---",
            "需要双域深度语义模型检测（网文/公众号独立校准）？免登录直接测：https://no.aishownow.cn/checker.html?utm_source=github&utm_medium=cli&utm_campaign=cliche-detector&utm_content=md-report",
            "需要 1:1 保真逐段去 AI 味（不改人设/不毁公众号排版）？免费试改：https://no.aishownow.cn/?utm_source=github&utm_medium=cli&utm_campaign=cliche-detector&utm_content=md-report",
        ]
    )
    return "\n".join(lines)


def format_html_report(res: AnalyzeResult) -> str:
    blocks = []
    for p in res.paragraphs:
        badge_bg = "#fee4e2" if p.level == "high_ai" else ("#fef0c7" if p.level == "suspected" else "#dcfce7")
        badge_fg = "#b42318" if p.level == "high_ai" else ("#b54708" if p.level == "suspected" else "#166534")
        blocks.append(
            f'<div style="border:1px solid #e5e7eb;border-radius:12px;padding:16px;margin-bottom:14px;background:#fff;">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">'
            f'<strong>第 {p.index} 段（{p.char_count} 字）</strong>'
            f'<span style="background:{badge_bg};color:{badge_fg};padding:2px 10px;border-radius:999px;font-size:12px;font-weight:600;">{html_lib.escape(p.label)} · {p.risk_score}</span>'
            f"</div>"
            f'<div style="line-height:1.85;font-size:15px;color:#1f2937;">{highlight_html(p.text, p.matched_phrases)}</div>'
            f"</div>"
        )
    return (
        "<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        f"<title>中文 AI 味体检报告 · {html_lib.escape(res.verdict_title)}</title></head>"
        "<body style='max-width:860px;margin:28px auto;padding:0 16px;font-family:-apple-system,BlinkMacSystemFont,\"PingFang SC\",\"Microsoft YaHei\",sans-serif;background:#f8fafc;color:#111827;'>"
        f"<h1 style='margin:0 0 8px;'>中文 AI 味体检报告（{html_lib.escape(res.scene)}）</h1>"
        f"<p style='color:#4b5563;margin:0 0 18px;'>综合风险分 <strong>{res.overall_score}</strong> · {html_lib.escape(res.verdict_title)} · 命中 {res.cliche_count} 处套话 · 句长心电图 <code>{html_lib.escape(res.ecg.sparkline)}</code>（CV={res.ecg.cv}）</p>"
        + "".join(blocks)
        + "<div style='padding:16px;border-radius:12px;background:#ecfdf5;border:1px solid #a7f3d0;margin-top:20px;'>"
        "<strong>想做深度语义检测或一键 1:1 保真精修？</strong><br>"
        "<a href='https://no.aishownow.cn/checker.html?utm_source=github&utm_medium=html_report&utm_campaign=cliche-detector&utm_content=checker'>免登录使用双域深度语义检测器 →</a> · "
        "<a href='https://no.aishownow.cn/?utm_source=github&utm_medium=html_report&utm_campaign=cliche-detector&utm_content=rewrite'>打开改笔润稿台（注册填码立领 200 体验积分） →</a>"
        "</div></body></html>"
    )
