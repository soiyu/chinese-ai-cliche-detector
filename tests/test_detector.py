"""Unit tests for chinese-ai-cliche-detector."""

import json
import unittest

from cliche_detector import analyze_text, format_html_report, format_markdown_report
from cliche_detector.cli import main as cli_main


NOVEL_AI_SAMPLE = (
    "夜色如墨，细雨敲打着青瓦屋檐。林默站在客栈二楼的走廊里，心中不禁感到一阵深深的寒意。"
    "他缓缓抬起头，看着远处那座矗立在迷雾中的高塔，脸上露出一丝复杂的神情。\n\n"
    "“你确定还要进去吗？”苏晴低声说道。她的声音在空荡的走廊里回荡，仿佛在宣告某种不可逆转的命运。"
    "林默只是轻轻握紧了腰间的长剑。他知道，这一次的决定——不是为了逃避过去，而是为了直面内心深处最真实的恐惧。"
)

NOVEL_HUMAN_SAMPLE = (
    "深渊骨龙的血线掉了8%，骨头猛地一震，狂暴开了！\n\n"
    "“盾墙没了！”主坦喊了一声。\n\n"
    "陈锋手心全是汗，盯着时间条：“副坦靠右爪，别抢仇恨。治疗大技能捏手里，吐息倒计时三、二、一，主坦挪！”\n\n"
    "绿焰擦着盾边炸在石台上，主坦血皮只剩一丝。副坦嘲讽拉住，后排总算喘过气来。"
)

GZH_AI_SAMPLE = (
    "## 📌 01 先搞清楚问题出在哪里\n\n"
    "值得注意的是，很多职场人在连续加班 3 周后，依然觉得自己效率很高。"
    "**换句话说，这其实是一种忙碌幻觉——不是你在推动工作，而是工作推着你转。** 归根结底，决策疲劳才是拖垮节奏的底层逻辑。\n\n"
    "> 💡 真相往往很残酷：表面上看是执行力不足，实际上是缺乏系统化的认知升级与闭环思维。总而言之，这不仅仅是一次时间管理失误。"
)


class TestClicheDetector(unittest.TestCase):
    def test_novel_ai_flagged_high(self):
        res = analyze_text(NOVEL_AI_SAMPLE, scene="novel")
        self.assertEqual(res.scene, "novel")
        self.assertGreaterEqual(res.cliche_count, 7)
        self.assertEqual(res.verdict_level, "high_ai")
        self.assertGreaterEqual(res.overall_score, 55.0)
        cats = {h.category for h in res.cliche_hits}
        self.assertIn("直白心理旁白", cats)
        self.assertIn("否定排比", cats)

    def test_novel_human_clean(self):
        res = analyze_text(NOVEL_HUMAN_SAMPLE, scene="novel")
        self.assertEqual(res.cliche_count, 0)
        self.assertEqual(res.verdict_level, "human")
        self.assertLess(res.overall_score, 25.0)
        self.assertGreater(res.ecg.sentence_count, 3)

    def test_gzh_ai_strips_markdown_and_flags(self):
        res = analyze_text(GZH_AI_SAMPLE, scene="gzh")
        self.assertEqual(res.scene, "gzh")
        self.assertGreaterEqual(res.cliche_count, 7)
        self.assertEqual(res.verdict_level, "high_ai")
        cats = {h.category for h in res.cliche_hits}
        self.assertIn("公文过渡套话", cats)
        self.assertIn("高频黑话空词", cats)

    def test_reports_and_json_roundtrip(self):
        res = analyze_text(NOVEL_AI_SAMPLE, scene="novel")
        md = format_markdown_report(res)
        self.assertIn("中文 AI 味体检报告", md)
        self.assertIn("utm_source=github", md)

        html = format_html_report(res)
        self.assertIn("<mark", html)
        self.assertIn("checker.html", html)

        payload = json.dumps(res.to_dict(), ensure_ascii=False)
        parsed = json.loads(payload)
        self.assertEqual(parsed["cliche_count"], res.cliche_count)

    def test_cli_empty_returns_nonzero(self):
        import io
        import contextlib

        buf = io.StringIO()
        with contextlib.redirect_stderr(buf):
            orig = cli_main.__globals__["sys"].stdin
            try:
                cli_main.__globals__["sys"].stdin = io.StringIO("   ")
                rc = cli_main([])
            finally:
                cli_main.__globals__["sys"].stdin = orig
        self.assertEqual(rc, 1)


if __name__ == "__main__":
    unittest.main()
