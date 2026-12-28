<div align="center">

# ✍️ Chinese AI Cliché Detector · 中文 AI 味体检与句长心电图

**零依赖开源中文 AI 味快检工具：专为中文网文、短剧剧本与微信公众号校准，逐句标红 10 大高频机器套话，并绘制「句长心电图」定位发僵段落。**

[![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![Dependencies](https://img.shields.io/badge/dependencies-0%20(stdlib%20only)-brightgreen.svg)](#快速开始)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

[快速开始](#-快速开始) · [魔搭在线体验](https://www.modelscope.cn/studios/soiyu6688/chinese-ai-cliche-detector) · [免登录双域深度检测](https://no.aishownow.cn/checker.html?utm_source=github&utm_medium=readme&utm_campaign=cliche-detector&utm_content=nav) · [改笔保真润稿台](https://no.aishownow.cn/?utm_source=github&utm_medium=readme&utm_campaign=cliche-detector&utm_content=nav) · [English](README_EN.md)

</div>

---

## 为什么通用英文检测器测中文网文/公众号总是误报？

绝大多数海外检测器（或粗糙词频脚本）没有区分中文体裁：
1. **把公众号正常的 `01/02/03` 结构化小标题误判成机器水文**；
2. **放过网文里极隐蔽的翻译腔、慢动作心理旁白和端着说话的对白**（例如「心中不禁感到一阵」「仿佛在宣告」「不是…而是…」）；
3. **只给一个冷冰冰的百分比，不告诉你到底哪一句露馅、怎么改才不毁人设与排版**。

本项目将 **改笔（Gaibi）** 线上检测器中的 **中文双域套话标红引擎** 与 **句长心电图（Burstiness CV）算法** 完整开源，纯 Python 标准库零依赖，1 秒出 Markdown / HTML 红标体检报告。

---

## ✨ 实测效果一览

| 样稿类型 | 命中高频 AI 套话 | 句长变异系数 (CV) | 风险评估 | 典型命中片段 |
|---|---:|---:|---|---|
| 网文 AI 原生初稿 | 8 处 | `0.26`（偏平直） | 🔴 **高风险（78.4）** | `夜色如墨`、`心中不禁感到一阵`、`仿佛在宣告`、`不是…而是…` |
| 公众号 AI 原生初稿 | 8 处 | `0.29`（略整齐） | 🔴 **高风险（82.1）** | `值得注意的是`、`换句话说`、`底层逻辑`、`表面上看…实际上…` |
| 真人网文实写片段 | 0 处 | `0.58`（起伏自然） | 🟢 **偏人类语感（0.0）** | 无高频套话命中 |

> 不想本地装环境，想直接测 **双域深度语义检测（区分网文与公众号，针对腾讯朱雀等主流中文 AI 检测维度重点校准）**？  
> 👉 **[免登录打开改笔在线深度检测器 →](https://no.aishownow.cn/checker.html?utm_source=github&utm_medium=readme&utm_campaign=cliche-detector&utm_content=online-checker)**  
> 🧪 也可在 **[魔搭 ModelScope 在线创空间（免梯子直连）](https://www.modelscope.cn/studios/soiyu6688/chinese-ai-cliche-detector)** 直接体验本开源工具的网页版。

---

## 🚀 快速开始

### 1. 命令行直接使用（纯标准库，零 `pip install` 依赖）

```bash
git clone https://github.com/soiyu/chinese-ai-cliche-detector.git
cd chinese-ai-cliche-detector

# 检测网文章节，输出 Markdown 报告
python -m cliche_detector --scene novel --input chapter01.txt --format md

# 检测微信公众号 Markdown，输出带红标的 HTML 体检页
python -m cliche_detector --scene gzh --input article.md --format html --output report.html

# 输出 JSON 接入自动化流水线 / CI / Agent
python -m cliche_detector --scene novel --input chapter01.txt --format json
```

### 2. 在 Python 代码或 Agent 工作流中调用

```python
from cliche_detector import analyze_text, format_markdown_report

res = analyze_text(your_text, scene="novel")  # scene: "novel" | "gzh" | "all"
print(res.overall_score, res.verdict_title, res.ecg.sparkline)
print(format_markdown_report(res))
```

> 检出高 AI 腔后不想手动逐句改？  
> 👉 **[直接粘贴到改笔旗舰保真润稿台，1:1 保真逐段去 AI 味（填邀请码注册立领 200 体验积分） →](https://no.aishownow.cn/?utm_source=github&utm_medium=readme&utm_campaign=cliche-detector&utm_content=quickstart)**

---

## 🫀 为什么删了套话还像 AI？看懂「句长心电图」

很多作者拿通用大模型加一段 2,000 字禁用词 Prompt 改完稿子，表面套话没了，读起来依然像机器——根因在于**句长分布拉成了一条直线（心电图平直）**：
* 通用大模型倾向于把每句话控制在 `18~28` 字左右的工整长度，变异系数 `CV < 0.28`；
* 真人写网文和爆款专栏，会在 **4~8 字的短促动作/对白** 和 **30+ 字的连贯铺陈** 之间急促切换（`CV` 通常 `> 0.45`）。

本工具会自动计算全篇句长序列、标准差、变异系数 `CV`、连续等长句段数，并绘制直观的字符级心电图（如 `▂▆▁█▃▂▇▁`）。

---

## 🔬 能力分级对比：何时用本地规则版 vs 线上深度版？

| 方案 | 覆盖能力 | 适合场景 | 入口 |
|---|---|---|---|
| **本开源库（规则 + 句长心电图）** | 10 大高频中文 AI 套话标红 + 句长心电图 | 离线极速初筛、批量脚本门禁、Agent 前置扫描 | 本仓库（MIT 开源） |
| **改笔在线双域深度检测器** | 规则标红 + **专训双域语义模型**（无套话也能识破隐性机器节奏，网文/公众号分别校准） | 发稿前免费终检（免登录即测，登录享更高额度） | [免登录直达](https://no.aishownow.cn/checker.html?utm_source=github&utm_medium=readme&utm_campaign=cliche-detector&utm_content=compare-table) |
| **本地免费开源 4B 去 AI 味模型** | 6GB 显存本地离线跑中文网文去 AI 味（Apache-2.0） | 有本地独显、追求 100% 离线隐私 | [魔搭国内高速](https://www.modelscope.cn/models/soiyu6688/Qwen3.5-4B-Novel-DeAI-v7.3) ｜ [Hugging Face](https://huggingface.co/soiyu/Qwen3.5-4B-Novel-DeAI-v7.3) |
| **改笔旗舰在线润稿台** | **强降朱雀等主流中文 AI 率 + 网文保人设不缩水 + 公众号 100% 排版无损** + 双栏红绿 Diff | 日更网文、短剧剧本、公众号爆文发前 5 分钟精修 | [打开改笔润稿台](https://no.aishownow.cn/?utm_source=github&utm_medium=readme&utm_campaign=cliche-detector&utm_content=rewrite-cta) |

---

## ☁️ 一键部署到魔搭创空间（ModelScope Studio）

仓库内置 [`modelscope_space/`](modelscope_space/) 目录，可直接部署为国内免梯子访问的 Gradio 免费在线 Demo，也可以直接打开我们已托管好的官方创空间体验：https://www.modelscope.cn/studios/soiyu6688/chinese-ai-cliche-detector

---

## 📚 配套开源与实战教程

* **本地开源 4B 网文去 AI 味工具集（Clean-Chunk + `llama.cpp`）**：[GitHub](https://github.com/soiyu/Qwen3.5-Novel-DeAI) ｜ [Gitee 国内镜像](https://gitee.com/soi_yu/Qwen3.5-Novel-DeAI)
* **AI 写网文从 0 到 1 系统教程（14 期连载 + 模板）**：[GitHub 开源手册](https://github.com/soiyu/ai-novel-writing-handbook) ｜ [Gitee 国内镜像](https://gitee.com/soi_yu/ai-novel-writing-handbook) ｜ [免梯子在线教程专区](https://no.aishownow.cn/tutorials/ai-novel-0-to-1/?utm_source=github&utm_medium=readme&utm_campaign=cliche-detector&utm_content=handbook)
* **微信公众号排版无损去 AI 味指南**：[阅读实测指南](https://no.aishownow.cn/guides/gongzhonghao-deai-guide.html?utm_source=github&utm_medium=readme&utm_campaign=cliche-detector&utm_content=gzh-cta)
* **作者实战交流 QQ 总群**：`1125224586`（备注 `GitHub` 或 `Gitee` 通过）

---

<div align="center">
Made with care by <a href="https://no.aishownow.cn/?utm_source=github&utm_medium=readme&utm_campaign=cliche-detector&utm_content=footer">改笔（Gaibi）</a> · 去掉 AI 味，留住你的本味
</div>
