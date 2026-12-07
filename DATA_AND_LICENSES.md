# Data and licenses

## Paper

"Clever Hans or Neural Theory of Mind? Stress Testing Social Reasoning in Large Language Models", EACL 2024, ACL Anthology 2024.eacl-long.138. The PDF is not included.

## Data and released outputs

- Source: https://github.com/salavi/Clever_Hans_or_N-ToM at commit a16b224e3b046405f14d59439fb58c8a548aa801: the Adv-CSFB stories (183), the released MC-probing prompts and the saved predictions of 5 GPT models.
- License: none. The repository has no license file, so none of its code, prompts or story text is copied into this package or its site. The scripts read a local clone outside the package (`../../cache/repos/Clever_Hans_or_N-ToM`).
- What this package stores: results/ holds story keys, listed positions, log-probabilities and scores computed by this study. The sha256 values of the inputs read are in BASELINE_FIDELITY.md (the two released output files) and PROTOCOL.md (the two prompt files).

## Models

- Qwen/Qwen2-0.5B-Instruct at revision c540970f9e29518b1d8f06ab8b24cba66ad77b6d, model.safetensors sha256 130282af0dfa9fe5840737cc49a0d339d06075f83c5a315c3372c9a0740d0b96. Apache License 2.0 (https://huggingface.co/Qwen/Qwen2-0.5B-Instruct). Not included; read from `../../cache/models/`.
- Qwen/Qwen2-1.5B-Instruct at revision 2ebb13f1f55edeb5bd4b108d0ad589397a6ee4ac, model.safetensors sha256 302e327795994403cb1e3cb6a3345c76b246b894d14078c936b570c83a4e9057: pinned for the unrun secondary run, not downloaded. Check its license before use.

## Software

- Python packages pinned in environment/uv.lock, with the license each declares in its installed metadata: numpy 2.2.6 (BSD-3-Clause), pytest 9.0.2 (MIT), torch 2.6.0 (BSD-3-Clause), transformers 4.52.4 (Apache 2.0).
- Site build tools: Vite (MIT) and TypeScript (Apache 2.0), development dependencies of website/ and not part of the built pages.
- Design checklist: Unslop (CC BY 4.0); see THIRD_PARTY_NOTICES.md.

## This package

Code and text written for this study are under the MIT License (LICENSE).
