---
title: "Spike: Colab T4 notebook and connection steps"
type: Spike
parent: "14-epic-m2-slm-triage-repo-map"
labels: [area:slm, prio:p1]
milestone: "M2 SLM triage + repo map"
---

## Goal
Create a Colab notebook that serves an SLM through an OpenAI-compatible endpoint and document the steps to connect thalix to it. Precondition to check first: whether Qwen3.6-35B-A3B fits a T4 (16 GB) at Q4 with a usable context length; state the estimate and the measured result, and record alternatives if it does not fit.

## Questions to answer
- Does Qwen3.6-35B-A3B fit a T4 (16 GB) at Q4 with a usable context length (estimated vs measured)?
- Which runtime should be used (Ollama or llama.cpp; avoid vLLM on T4)?
- Which quantization and context length work reliably?
- How is the endpoint exposed safely, and how long does a Colab session last?

## Acceptance criteria
- [ ] Precondition check (Qwen3.6-35B-A3B on T4 16 GB at Q4) is documented with estimate, measured result, and alternatives if needed
- [ ] Colab notebook serves an OpenAI-compatible endpoint
- [ ] Connection steps for thalix are documented
