# NanoBanana Tech: AI-Powered Scientific Figure Generation Pipeline

## Abstract

We present NanoBanana Tech, an end-to-end pipeline for automatically generating publication-quality scientific method figures from research papers and ideas. The system leverages large language models (LLMs) for intelligent figure planning and multimodal AI for high-fidelity image generation, specifically optimized for Nature-series journal visual standards.

## Problem Statement

Creating high-quality method figures for scientific papers is time-consuming and requires both technical understanding and design skills. Existing tools either:
1. Require manual design work (PowerPoint, Illustrator)
2. Generate low-quality or inconsistent outputs
3. Fail to handle text rendering properly (garbled, rotated, or distorted text)

## Method Overview

### 1. Intelligent Planning Stage (Plan Model)

The system uses an LLM to analyze research documents and generate a structured JSON specification containing:
- Paper metadata extraction (title, summary, key points)
- Automatic figure categorization (pipeline, architecture, algorithm, data flow)
- Layout recommendations based on content type
- Chinese/English label generation with text risk assessment

### 2. Prompt Engineering Module

A sophisticated prompt builder that:
- Applies standardized Nature-journal style prefix
- Selects optimal layout templates (horizontal pipeline, flowchart, card grid, etc.)
- Enforces text rendering constraints (horizontal, clear, non-garbled)
- Generates negative prompts to avoid common AI image generation issues

### 3. Text Risk Assessment

Novel risk checker that identifies potential text rendering issues:
- `text_overflow`: Too many text elements
- `long_labels`: Labels exceeding 6 characters
- `pseudocode_heavy`: Algorithm figures with excessive text
- `chinese_dense`: High Chinese character density

Provides actionable mitigation suggestions (numbered labels, post-processing overlay).

### 4. Image Generation with Retry

Robust generation pipeline using multimodal AI models:
- Automatic retry mechanism (max 2 attempts)
- Response parsing (base64, URL, JSON formats)
- Manifest tracking for reproducibility

### 5. Post-Processing Strategy

Optional Pillow-based text overlay for cases where AI-generated text is unclear:
- Preserve AI-generated visual layout
- Overlay crisp vector text at specified positions

## Key Innovations

1. **Style-First Approach**: Fixed Nature-journal style prefix ensures consistent, publication-ready outputs
2. **Risk-Aware Planning**: Proactive identification of text rendering risks before generation
3. **Category-Adaptive Sizing**: Horizontal layouts (2560x1440) for pipelines, square (2048x2048) for details
4. **Structured Output**: JSON-based planning enables reproducibility and iteration

## System Architecture

```
Input (Paper/Idea)
       ↓
┌─────────────────┐
│  Plan Model     │ ← LLM for analysis
│  (Analysis)     │
└────────┬────────┘
         ↓
┌─────────────────┐
│ Prompt Builder  │ ← Style prefix + Layout + Labels
│ + Risk Checker  │
└────────┬────────┘
         ↓
┌─────────────────┐
│  Image Model    │ ← Multimodal AI for generation
│  (Generation)   │
└────────┬────────┘
         ↓
┌─────────────────┐
│ Post-Processing │ ← Optional text overlay
│   (Pillow)      │
└────────┬────────┘
         ↓
    Output Figures
```

## Experimental Setup

- Planning Model: Configurable LLM
- Image Model: Configurable multimodal model
- Default Resolution: 2048x2048 (square) / 2560x1440 (horizontal)

## Expected Outputs

For this paper, we expect to generate:
1. **Overall Pipeline** (Fig1): End-to-end system flow from input to output
2. **Architecture Detail** (Fig2): Prompt Builder internal structure
3. **Algorithm Flowchart** (Fig3): Text risk checking algorithm
4. **Data Processing** (Fig4): JSON spec transformation flow

## Conclusion

NanoBanana Tech demonstrates that combining LLM-based planning with multimodal generation can produce publication-quality scientific figures with minimal human intervention, while proactively addressing common AI image generation limitations.