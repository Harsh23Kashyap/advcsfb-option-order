# Third-party notices

## Unslop (design checklist used for the site review)

The site's visual review followed "unslop" by Damir Sokolovsky (https://github.com/heydamir/unslop, commit 620163e, https://heydamir.design/unslop), licensed under Creative Commons Attribution 4.0 International (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/). No unslop files are copied into this package; website/UNSLOP_REVIEW.md records which of its signs were checked and what changed.

## Qwen2-0.5B-Instruct (model used for the extension run)

https://huggingface.co/Qwen/Qwen2-0.5B-Instruct, Apache License 2.0. The weights were read from a shared local cache and are not included here; results/ holds only the scores this study computed.

## Adv-CSFB data and released outputs

https://github.com/salavi/Clever_Hans_or_N-ToM at commit a16b224e3b046405f14d59439fb58c8a548aa801. The repository has no license file, so none of its code, prompts or story text is copied into this package or its site. The results files store story keys, positions and scores computed by this study.

## Site build tools

Vite (MIT License) and TypeScript (Apache License 2.0) are development dependencies of website/ and are not part of the built pages.

## Python dependencies (environment/uv.lock)

numpy 2.2.6 (BSD-3-Clause), pytest 9.0.2 (MIT), torch 2.6.0 (BSD-3-Clause) and transformers 4.52.4 (Apache 2.0), as declared in their installed package metadata. They are installed by `uv sync` and not included in this package.

## This package

Code and text written for this study: MIT License, in LICENSE.
