"""ModelScope Studio (魔搭创空间) App — 中文网文 & 公众号 AI 味套话检测 + 句长心电图."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import gradio as gr

# Allow running from repo nested modelscope_space/ OR flat ModelScope Studio root
HERE = Path(__file__).resolve().parent
for candidate in (HERE, HERE.parent):
    if str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

from cliche_detector import analyze_text, highlight_html  # noqa: E402

PRESETS = {
    "网文 AI 初稿示例": (
        "novel",
        "夜色如墨，细雨敲打着青瓦屋檐。林默站在客栈二楼的走廊里，心中不禁感到一阵深深的寒意。"
        "他缓缓抬起头，看着远处那座矗立在迷雾中的高塔，脸上露出一丝复杂的神情。\n\n"
        "“你确定还要进去吗？”苏晴突然停下脚步，低声说道。她的声音在空荡的走廊里回荡，仿佛在宣告某种不可逆转的命运。"
        "林默没有立刻回答，只是轻轻握紧了腰间的长剑。他知道，这一次的决定——不是为了逃避过去，而是为了直面内心深处最真实的恐惧。",
    ),
    "公众号 AI 初稿示例": (
        "gzh",
        "## 📌 01 先搞清楚问题出在哪里\n\n"
        "值得注意的是，很多职场人在连续加班 3 周后，依然觉得自己效率很高。"
        "**换句话说，这其实是一种“忙碌幻觉”——不是你在推动工作，而是工作推着你转。** 归根结底，决策疲劳才是拖垮节奏的底层逻辑。\n\n"
        "> 💡 真相往往很残酷：超过 68% 的无效加班，都在重复处理本来可以提前归档的信息。表面上看是执行力不足，实际上是缺乏系统化的认知升级与闭环思维。",
    ),
    "真人网文对照示例": (
        "novel",
        "深渊骨龙的血线到了8%，它身上的骨头猛然一震，狂暴开启！\n\n"
        "“盾墙没了！”主坦喊道。\n\n"
        "陈锋看着时间条，汗水顺着手指滴落：“副坦靠上右爪，不要急着拉仇恨，治疗最后的大技能留着。第一次吐息倒计时，三、二、一……主坦走位！”\n\n"
        "绿焰贴着盾牌打在了石台上，主坦血线只剩一丝，减伤正好消失。“副坦嘲讽，往左边转！加血，两秒！”",
    ),
}

UTM_CHECKER = (
    "https://no.aishownow.cn/checker.html"
    "?utm_source=modelscope&utm_medium=space&utm_campaign=cliche-detector&utm_content=deep-checker"
)
UTM_REWRITE = (
    "https://no.aishownow.cn/"
    "?utm_source=modelscope&utm_medium=space&utm_campaign=cliche-detector&utm_content=rewrite-cta"
)
UTM_TUTORIAL = (
    "https://no.aishownow.cn/tutorials/ai-novel-0-to-1/"
    "?utm_source=modelscope&utm_medium=space&utm_campaign=cliche-detector&utm_content=tutorial"
)


def run_detect(text: str, scene_label: str):
    if not text or len(text.strip()) < 20:
        return (
            "<div style='padding:14px;border-radius:10px;background:#fef2f2;color:#b42318;'>请至少输入 20 字以上的中文网文或公众号正文。</div>",
            [],
            "样本偏短",
        )
    scene = "gzh" if "公众号" in scene_label else "novel"
    res = analyze_text(text[:5000], scene=scene)

    color = "#b42318" if res.verdict_level == "high_ai" else ("#b54708" if res.verdict_level == "suspected" else "#166534")
    bg = "#fef2f2" if res.verdict_level == "high_ai" else ("#fffbeb" if res.verdict_level == "suspected" else "#ecfdf5")

    para_html = []
    for p in res.paragraphs:
        p_badge = "显著 AI 腔" if p.level == "high_ai" else ("疑似机器味" if p.level == "suspected" else "偏人类语感")
        para_html.append(
            f"<div style='border:1px solid #e5e7eb;border-radius:10px;padding:12px 14px;margin-bottom:10px;background:#fff;'>"
            f"<div style='font-size:12px;color:#6b7280;margin-bottom:6px;'><strong>第 {p.index} 段</strong> · {p.char_count} 字 · {p_badge}（风险 {p.risk_score}）</div>"
            f"<div style='line-height:1.85;font-size:14.5px;color:#111827;'>{highlight_html(p.text, p.matched_phrases)}</div>"
            f"</div>"
        )

    summary_html = (
        f"<div style='padding:14px 16px;border-radius:12px;background:{bg};border:1px solid #e5e7eb;margin-bottom:12px;'>"
        f"<div style='font-size:18px;font-weight:700;color:{color};'>综合 AI 味风险：{res.overall_score} / 100 · {res.verdict_title}</div>"
        f"<div style='margin-top:6px;font-size:13.5px;color:#374151;'>{res.verdict_summary}</div>"
        f"<div style='margin-top:10px;display:flex;gap:10px;flex-wrap:wrap;'>"
        f"<a href='{UTM_CHECKER}' target='_blank' style='display:inline-block;padding:7px 14px;border-radius:8px;background:#0f766e;color:#fff;text-decoration:none;font-weight:600;font-size:13px;'>免登录升级双域深度语义检测 →</a>"
        f"<a href='{UTM_REWRITE}' target='_blank' style='display:inline-block;padding:7px 14px;border-radius:8px;background:#111827;color:#fff;text-decoration:none;font-weight:600;font-size:13px;'>用改笔旗舰台一键 1:1 保真去味（填码领 200 积分） →</a>"
        f"</div></div>"
        + "".join(para_html)
    )

    table_rows = [[h.category, h.count, "、".join(h.samples[:4]), h.tip] for h in res.cliche_hits]
    ecg_md = (
        f"**句长心电图**：`{res.ecg.sparkline or '-'}`  \n"
        f"- 有效句数：`{res.ecg.sentence_count}` ｜ 平均句长：`{res.ecg.avg_len} 字` ｜ 标准差：`{res.ecg.std_len}` ｜ 变异系数 CV：`{res.ecg.cv}` ｜ 最长连续等长句：`{res.ecg.uniform_run_max}`  \n"
        f"- 节奏诊断：**{res.ecg.rhythm_label}** — {res.ecg.rhythm_tip}"
    )
    return summary_html, table_rows, ecg_md


def load_preset(name: str):
    sc, txt = PRESETS[name]
    return txt, ("公众号 / 专栏文章" if sc == "gzh" else "网文 / 短剧剧本")


with gr.Blocks(title="中文网文 & 公众号 AI 味检测器（免费开源版）") as demo:
    gr.Markdown(
        f"""
# ✍️ 中文网文 & 公众号 AI 味检测器 · 句长心电图（免费免登录）

由 **改笔（Gaibi）** 开源的零门槛中文 AI 腔快检工具：自动标红 **10 大类网文/公众号高频机器套话**，并生成 **句长心电图（Burstiness CV）** 诊断文章为什么一读就像 AI。

- 🔍 想查**深层语义指纹**（无套话也能查、网文/公众号双域校准）？→ **[免登录直达双域深度检测器]({UTM_CHECKER})**
- ✨ 想**一键 1:1 保真去 AI 味**（不改人设、不毁公众号排版）？→ **[改笔旗舰保真润稿台（填邀请码注册共领 200 积分）]({UTM_REWRITE})**
- 📚 配套连载：→ **[《AI 实战写网文：从 0 到 1》14 期免费教程]({UTM_TUTORIAL})** ｜ 作者实战 QQ 群：`1125224586`
"""
    )

    with gr.Row():
        scene_radio = gr.Radio(
            choices=["网文 / 短剧剧本", "公众号 / 专栏文章"],
            value="网文 / 短剧剧本",
            label="选择检测体裁（独立校准规则）",
        )
        with gr.Row():
            btn_p1 = gr.Button("填入：网文 AI 示例", size="sm")
            btn_p2 = gr.Button("填入：公众号 AI 示例", size="sm")
            btn_p3 = gr.Button("填入：真人网文对照", size="sm")

    inp = gr.Textbox(
        lines=9,
        max_lines=18,
        label="粘贴待检中文正文（单次支持 5,000 字，纯内存计算不留存）",
        placeholder="粘贴网文章节或公众号 Markdown 正文...",
    )
    run_btn = gr.Button("开始体检（标红套话 + 生成句长心电图）", variant="primary")

    out_html = gr.HTML(label="逐段标红定位")
    out_ecg = gr.Markdown(label="句长心电图分析")
    out_table = gr.Dataframe(
        headers=["套话类别", "命中次数", "原文片段", "保真修改建议"],
        datatype=["str", "number", "str", "str"],
        interactive=False,
        label="命中套话明细",
    )

    btn_p1.click(lambda: load_preset("网文 AI 初稿示例"), outputs=[inp, scene_radio])
    btn_p2.click(lambda: load_preset("公众号 AI 初稿示例"), outputs=[inp, scene_radio])
    btn_p3.click(lambda: load_preset("真人网文对照示例"), outputs=[inp, scene_radio])
    run_btn.click(run_detect, inputs=[inp, scene_radio], outputs=[out_html, out_table, out_ecg])

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", "7860")))
