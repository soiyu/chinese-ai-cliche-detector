# Chinese AI Cliché Detector (by Gaibi / 改笔)

Zero-dependency Python toolkit for spotting machine-generated Chinese writing patterns ("AI flavor / AI味") in **Chinese webnovels** and **WeChat Official Account (公众号) articles**.

- **10 domain-calibrated cliché categories** (direct emotional narration, grand metaphors, translationese, stiff dialogue, official transitions, buzzwords, symmetric contrast shells, negation parallelism, explanatory dashes).
- **Sentence-Length ECG (Burstiness CV)**: quantifies robotic rhythm flatness even when surface clichés are stripped.
- **Markdown / HTML (red-highlighted) / JSON outputs** + ready-to-deploy **ModelScope Gradio Studio** (`modelscope_space/`).

## Quick Start

```bash
python -m cliche_detector --scene novel --input chapter.txt --format md
python -m cliche_detector --scene gzh --input article.md --format html --output report.html
```

## Online Deep Semantic Detector & 1:1 Fidelity Rewriter

- **Online Gradio Demo (ModelScope Studio, No VPN Needed in China)**: [soiyu6688/chinese-ai-cliche-detector](https://www.modelscope.cn/studios/soiyu6688/chinese-ai-cliche-detector)
- **Free No-Login Dual-Domain Semantic Detector (Chinese Novel & WeChat GZH)**: [https://no.aishownow.cn/checker.html](https://no.aishownow.cn/checker.html?utm_source=github&utm_medium=readme_en&utm_campaign=cliche-detector&utm_content=checker)
- **Gaibi Flagship Fidelity Polish Workbench**: [https://no.aishownow.cn/](https://no.aishownow.cn/?utm_source=github&utm_medium=readme_en&utm_campaign=cliche-detector&utm_content=rewrite)
- **Open-Source 4B Local De-AI Model (6GB VRAM, Apache-2.0)**: [ModelScope](https://www.modelscope.cn/models/soiyu6688/Qwen3.5-4B-Novel-DeAI-v7.3) | [Hugging Face](https://huggingface.co/soiyu/Qwen3.5-4B-Novel-DeAI-v7.3)

See [README.md](README.md) for full Chinese documentation.
