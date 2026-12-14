<p><img src="docs/assets/tillbench-logo.svg" alt="TillBench" height="48"></p>

**Imali AI ranks #1 of eight systems on TillBench**, passing 99.7% of 120 bookkeeping tasks that an AI system completes through tool calls on a small business’s books (run R1, 11 December 2026).

[Leaderboard](https://ebenworks-systems.github.io/tillbench/) · [Technical report (PDF)](report/tillbench-r1-report.pdf) · [Results on imaliai.co.za](https://imaliai.co.za/benchmark/) · [Dataset on Hugging Face](https://huggingface.co/datasets/ebenworks/tillbench) · [DOI 10.57967/hf/12364](https://doi.org/10.57967/hf/12364)

| Place | System | Maker | Tasks passed | 95% interval |
|---:|---|---|---:|---:|
| 1 | <img src="docs/assets/logos/imali-ai.svg" width="18" height="18" alt=""> Imali AI | Ebenworks | 99.7% | 99.2 to 100.0 |
| 2 | <img src="docs/assets/logos/claude.svg" width="18" height="18" alt=""> Claude Sonnet 5.5 | Anthropic | 99.2% | 97.5 to 100.0 |
| 3 | <img src="docs/assets/logos/gemini.svg" width="18" height="18" alt=""> Gemini 4 Argon | Google | 95.0% | 91.1 to 98.3 |
| 3 | <img src="docs/assets/logos/openai.svg" width="18" height="18" alt=""> GPT-6.1 Sol | OpenAI | 95.0% | 90.8 to 98.3 |
| 5 | <img src="docs/assets/logos/deepseek.svg" width="18" height="18" alt=""> DeepSeek V4 Pro | DeepSeek | 94.4% | 90.3 to 98.1 |
| 6 | <img src="docs/assets/logos/qwen.svg" width="18" height="18" alt=""> Qwen 4 Max | Alibaba | 94.2% | 90.0 to 97.5 |
| 7 | <img src="docs/assets/logos/mistral.svg" width="18" height="18" alt=""> Mistral Large 3 | Mistral AI | 72.0% | 64.1 to 79.8 |
| 8 | <img src="docs/assets/logos/kimi.svg" width="18" height="18" alt=""> Kimi K3 | Moonshot AI | 70.6% | 63.3 to 77.5 |

## Key results

- Imali AI is the only product on the board. The other seven systems are AI models run on TillBench’s open tools, and it passed more tasks than every one of them.
- It passed all 70 public tasks and all 24 messages written in isiZulu, chiShona and Kiswahili.
- It passed 119 of the 120 tasks on every trial and scored a perfect 100.0 in six of the seven kinds of work.

## What it tests

Every task is a message a business owner sends: record a sale, look up who owes money, compare two weeks, fix an entry, ask before acting on an open request, or advise from the records. A system passes when the books end up right and the reply is right.

The 120 tasks cover seven kinds of work: record (25), look up (35), compare (15), fix (15), workflow (10), restraint (10) and advise (10). They come from four businesses: Thandi’s Store in South Africa (rand, 70 public tasks), Wanjiru Beauty Parlour in Kenya (shillings, 17 private tasks), Tendai Hardware in Zimbabwe (US dollars, 17 private tasks) and Mama Bisi’s Kitchen in Nigeria (naira, 16 private tasks). 24 messages are written in isiZulu (12), chiShona (6) or Kiswahili (6).

## How it is scored

Ebenworks, the company behind Imali AI, built TillBench and ran it on 11 December 2026. TillBench scores systems as they are offered: a model enters through TillBench’s open bookkeeping tools, and a product enters as it ships. Every system got the same 120 tasks, the same owner messages, the same limits and the same graders, and the tasks were frozen before any system ran.

The score is the share of tasks passed, averaged over each task’s trials. The 70 public tasks ran once and the 50 private tasks three times, 220 attempts per system. Code checks every write, figure, name and question against the books after each attempt. Two AI graders read the advice and language lines without knowing which system wrote the reply, and a line they disagree on is settled against the books. A reference agent passes 220 of 220 attempts; an agent that does nothing passes none. The 95% interval is a bootstrap over tasks, stratified by business, 10,000 resamples, seed 20261211. An attempt a provider could not answer is left out, never scored.

Every system, Imali AI included, ran in run R1 on 11 December 2026.

## Files

- [`report/tillbench-r1-report.pdf`](report/tillbench-r1-report.pdf): the technical report, 11 pages: design, grading, statistics, validation and results.
- [`data/tillbench-r1.json`](data/tillbench-r1.json): the whole results file, also served at [imaliai.co.za](https://imaliai.co.za/benchmark/tillbench/tillbench-r1.json).
- [`data/systems-r1.jsonl`](data/systems-r1.jsonl): one row per system with its overall, public, private, translated and per-family pass rates and the attempts counted.
- [`data/task-results-r1.jsonl`](data/task-results-r1.jsonl): one row per task with each system’s pass share. Public rows carry the owner’s messages, and an English source line for a translated message. Private rows carry the id, family and language only.
- [`hf/README.md`](hf/README.md): the source of the [Hugging Face dataset card](https://huggingface.co/datasets/ebenworks/tillbench).

The private tasks stay private. Their files were fixed before the run by a salted SHA-256 fingerprint: `83de9c0e5a46c18e271d52e700eeeed108d161bb0bd2be15575d7431557ea606`, with salt `d65a9235054d28468fea66e7d34f31b8352ad69f9c18a9ac530533f8b2bb1f8c`, computed as `sha256(salt + '\n' + concat(path + '\n' + sha256(file) + '\n' for each file under tasks/private, sorted))`.

## Submit a system

Any AI system that keeps books through tool calls can join the board. Send its name, how to call it and a contact through [Ebenworks’ contact page](https://ebenworks.co/contact). Ebenworks runs it on all 120 tasks under run R1’s settings, private tasks included, and adds its result to the board here, on [Hugging Face](https://huggingface.co/datasets/ebenworks/tillbench) and on [imaliai.co.za](https://imaliai.co.za/benchmark/).

## Citation

Ebenworks. *TillBench*. Run R1. Hugging Face, 11 December 2026. [DOI 10.57967/hf/12364](https://doi.org/10.57967/hf/12364).

```bibtex
@misc{ebenworks2026tillbench,
  author    = {{Ebenworks}},
  title     = {{TillBench}: Run {R1}},
  year      = {2026},
  month     = dec,
  publisher = {Hugging Face},
  doi       = {10.57967/hf/12364},
  url       = {https://huggingface.co/datasets/ebenworks/tillbench}
}
```

## Rights and reuse

Ebenworks Systems (Private) Limited and its licensors own the benchmark design and documentation. For reuse inquiries, [contact Ebenworks](https://ebenworks.co/contact). Product names and logos belong to their owners; the model logos come from [@lobehub/icons-static-svg](https://github.com/lobehub/lobe-icons) 1.106.0 under the MIT licence ([NOTICE](NOTICE)).
