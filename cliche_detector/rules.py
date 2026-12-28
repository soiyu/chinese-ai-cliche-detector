"""Domain-calibrated Chinese AI cliché rules for webnovels and WeChat Official Accounts."""

from dataclasses import dataclass
import re
from typing import List, Pattern


@dataclass(frozen=True)
class ClicheRule:
    id: str
    scene: str  # "both" | "novel" | "gzh"
    category: str
    weight: float
    tip: str
    pattern: Pattern[str]


RULES: List[ClicheRule] = [
    ClicheRule(
        id="both_neg_parallel",
        scene="both",
        category="否定排比",
        weight=14.0,
        tip="大模型高频工整转折壳，建议删掉「不是…而是…」，直接落到具体事实或动作。",
        pattern=re.compile(r"(?:并不是|不是)[^，。！？\n]{2,18}，(?:而是|反而是)"),
    ),
    ClicheRule(
        id="both_explain_dash",
        scene="both",
        category="解释型破折号",
        weight=10.0,
        tip="频繁插入破折号做抽象解释容易显机器味，可拆成干脆短句。",
        pattern=re.compile(r"——[^，。！？\n]{3,28}"),
    ),
    ClicheRule(
        id="novel_direct_emotion",
        scene="novel",
        category="直白心理旁白",
        weight=16.0,
        tip="把「不禁感到一阵」「涌起一股暖流」等情绪标签改写成具体肢体动作或感官细节。",
        pattern=re.compile(
            r"(?:心中)?不禁感到一阵|感到一阵深深的|心中涌起一股暖流|心中没有丝毫波澜|"
            r"脸上露出一丝复杂的神情|眼神里流露出一种|眼中闪过一丝|内心深处最真实的"
        ),
    ),
    ClicheRule(
        id="novel_grand_metaphor",
        scene="novel",
        category="宏大比喻与升华",
        weight=16.0,
        tip="去掉「仿佛在宣告」「命运的齿轮」等播音腔旁白，用实景声响或人物反应收尾。",
        pattern=re.compile(
            r"仿佛在宣告|仿佛所有的[^，。！？\n]{1,10}都在这一刻|命运的齿轮|"
            r"烟消云散|空气瞬间凝固|不可逆转的命运|一场[^，。！？\n]{0,6}风暴正在酝酿"
        ),
    ),
    ClicheRule(
        id="novel_translationese",
        scene="novel",
        category="翻译腔与慢动作",
        weight=13.0,
        tip="清除「在某种程度上而言」「缓缓抬起头」「嘴角勾起一抹」等西化书面语和注水副词。",
        pattern=re.compile(
            r"在某种程度上(?:而言|来说)?|缓缓(?:地)?抬起|轻轻握紧|嘴角勾起一抹|"
            r"瞳孔猛缩|倒吸一口凉气|用一种[^，。！？\n]{2,14}的声音说道|夜色如墨"
        ),
    ),
    ClicheRule(
        id="novel_stiff_dialogue",
        scene="novel",
        category="端着说话的对白",
        weight=15.0,
        tip="按角色身份砍短句子，去掉「我之所以……是为了……」这类汇报式台词。",
        pattern=re.compile(r"我之所以[^，。！？\n]{2,20}(?:并不是|不是|是为了)|希望你能认清现实"),
    ),
    ClicheRule(
        id="gzh_official_transition",
        scene="gzh",
        category="公文过渡套话",
        weight=15.0,
        tip="删掉「值得注意的是」「换句话说」「归根结底」等助手式衔接词，直接切入观点或案例。",
        pattern=re.compile(
            r"值得注意的是|换句话说|换言之|归根结底|不难发现|"
            r"从某种意义上(?:来说|说|而言)|总而言之|综上所述|显而易见的是|不可否认的是"
        ),
    ),
    ClicheRule(
        id="gzh_buzzword",
        scene="gzh",
        category="高频黑话空词",
        weight=14.0,
        tip="把「底层逻辑」「赋能」「抓手」「真相往往很残酷」换成具体可感知的日常大白话。",
        pattern=re.compile(
            r"底层逻辑|真相往往很残酷|核心抓手|深度赋能|认知升级|降维打击|闭环思维|情绪价值"
        ),
    ),
    ClicheRule(
        id="gzh_symmetric_shell",
        scene="gzh",
        category="工整对比套壳",
        weight=13.0,
        tip="打破「表面上看…实际上…」「既要…又要…」的教科书对称句型。",
        pattern=re.compile(
            r"表面上看[^，。！？\n]{2,16}，?(?:实际上|其实)|既要[^，。！？\n]{2,12}，?又要"
        ),
    ),
    ClicheRule(
        id="gzh_forced_elevation",
        scene="gzh",
        category="结尾强行升华",
        weight=12.0,
        tip="删掉鸡汤式宏大总结，用一句具体行动建议或克制的事实收束全文。",
        pattern=re.compile(
            r"这不仅仅是一次[^，。！？\n]{2,16}|在这个充满不确定性的时代|愿每一个努力的人"
        ),
    ),
]


def get_rules_for_scene(scene: str) -> List[ClicheRule]:
    sc = (scene or "novel").strip().lower()
    if sc not in ("novel", "gzh", "all"):
        sc = "novel"
    if sc == "all":
        return list(RULES)
    return [r for r in RULES if r.scene in ("both", sc)]
