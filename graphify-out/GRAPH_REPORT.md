# Graph report — eiadmazenar-gif/General

Knowledge graph of the repository's only content, the vendored `skills/remove-ai-marks` skill (8 Markdown files, no code). Entities and relations were extracted from the prose by hand and are listed in `build_graph.py`; every edge records the file it came from.

- **Nodes:** 88  ·  **Edges:** 158  ·  **Communities:** 8  ·  **Orphans:** 0
- **Files:** `graph.json` (data), `graph.html` (interactive view), this report.

## Hub nodes (highest degree)

| Node | Type | Community | Degree |
| --- | --- | --- | --- |
| Layer B (statistical rewrite) | layer | Text marks (Layer A / B) | 16 |
| POST /clean | endpoint | HTTP service API | 14 |
| Cleaning HTTP service | service | HTTP service API | 12 |
| GET /capabilities | endpoint | HTTP service API | 12 |
| clean_file.py | script | File & container metadata | 10 |
| SKILL.md (remove-ai-marks) | document | Skill & documents | 9 |
| Hard-bound C2PA / Content Credentials | mark_class | File & container metadata | 9 |
| mark-classes.md | document | Skill & documents | 8 |
| Statistical token-sampling marks | mark_class | Text marks (Layer A / B) | 7 |
| DiffusionPurification | backend | Pixel / audio / video | 7 |
| Layer A (Unicode hygiene) | layer | Text marks (Layer A / B) | 7 |
| clean_image.py | script | File & container metadata | 7 |

## Communities

**Skill & documents** (12): SKILL.md (remove-ai-marks), mark-classes.md, Workflow: classify → inspect → clean → Layer B → report, vendor-notes.md, how-claude-marks.md, ethics.md, markdiffusion.md, Honest report, NOTICE.md, removal-matrix.md, guillaumemeyer/watermarks-remover (MIT), Thin-client design

**HTTP service API** (19): POST /clean, Cleaning HTTP service, GET /capabilities, POST /detect, option: strategy, option: deep_images, option: clean_attachments, option: remove_pixel, option: remove_audio_watermark, GET /health, POST /inspect, option: detect_before / detect_after, options: nfkc / aggressive_homoglyphs, WATERMARKS_SERVICE_URL, WATERMARKS_SERVER_API_KEY, GET /openapi.json, docker compose / make serve / GHCR, audit_dir.py (exit 0/1/2/3), config/clean_strategy.json

**Text marks (Layer A / B)** (16): Layer B (statistical rewrite), Statistical token-sampling marks, Layer A (Unicode hygiene), Rewrite with non-origin model, Edit-based marks (invisible Unicode), rewrite_text.py, Stylometry scorer (score_stylometry.py), Load-bearing invisibles preserved, clean_text.py / inspect_text.py, tactic: paraphrase, tactic: humanize, tactic: back-translate, tactic: structural, tactic: code, tactic: mlm (roberta-large), Production marks are token-by-token

**File & container metadata** (16): clean_file.py, Hard-bound C2PA / Content Credentials, clean_image.py, PDF, exiftool, av_meta.py (clean_av), qpdf, AI metadata (EXIF / XMP / props), TeX / LTX (source-level), WAV / MP3 / MP4 / MOV, ghostscript, c2patool, Images: PNG/JPEG/WebP/AVIF/HEIC/GIF/TIFF/BMP, DOCX / XLSX / PPTX / ODT / EPUB, HTML / Markdown / SVG, Naming-field rule for metadata values

**Pixel / audio / video** (7): DiffusionPurification, Pixel-domain image watermarks, CtrlRegen (noai-watermark), TrustMark video watermark, ffmpeg, Audio watermarks (silentcipher/AudioSeal/WavMark), Tree-Ring-class schemes

**Detection & harnesses** (6): MarkLLM harness (detect_text_watermark.py), MarkDiffusion harness (THU-BPM), reverse-SynthID scorer, claude-text detector (not yet public), Kirchenbauer (KGW) green-list, Same-config-only caveat

**Vendors & policy** (7): Anthropic / Claude, Google Gemini / SynthID, Industry two-layer model (C2PA + SynthID), OpenAI / ChatGPT, SynthID-Text (Tournament sampling), Open-weight LLMs, EU AI Act Art. 50(2)

**Ethics & out of scope** (5): Residual risk (no 'undetectable' claim), C2PA soft binding, Intended use: own content only, Data-driven / backdoor marks, SynthID audio/video

## Bridges (nodes linking the most communities)

- **GET /capabilities** → Detection & harnesses, File & container metadata, Pixel / audio / video, Text marks (Layer A / B)
- **mark-classes.md** → Ethics & out of scope, File & container metadata, Pixel / audio / video, Text marks (Layer A / B)
- **Anthropic / Claude** → Detection & harnesses, File & container metadata, Skill & documents, Text marks (Layer A / B)
- **Google Gemini / SynthID** → Detection & harnesses, Ethics & out of scope, Pixel / audio / video, Text marks (Layer A / B)
- **Industry two-layer model (C2PA + SynthID)** → Ethics & out of scope, File & container metadata, Pixel / audio / video, Skill & documents
- **Layer B (statistical rewrite)** → Ethics & out of scope, HTTP service API, Skill & documents
- **POST /clean** → File & container metadata, Skill & documents, Text marks (Layer A / B)
- **Hard-bound C2PA / Content Credentials** → Ethics & out of scope, Skill & documents, Vendors & policy

## Strongest cross-community links

- HTTP service API ↔ File & container metadata: 11 edges
- HTTP service API ↔ Pixel / audio / video: 7 edges
- Text marks (Layer A / B) ↔ Vendors & policy: 7 edges
- Skill & documents ↔ Ethics & out of scope: 6 edges
- HTTP service API ↔ Detection & harnesses: 6 edges
- HTTP service API ↔ Skill & documents: 5 edges
- HTTP service API ↔ Text marks (Layer A / B): 5 edges
- Skill & documents ↔ Text marks (Layer A / B): 4 edges

## Observations

- `POST /clean` and `GET /capabilities` are the structural centre: the skill is a thin client, so almost every capability is reached through the external service, and `/capabilities` gates which backends the agent may promise.
- Layer B (statistical rewrite) is the highest-degree node: it ties the text cluster to the API (`strategy`, `/clean`), the workflow, and the residual-risk statement, since the docs call it best-effort rather than verifiable.
- Every detection harness (MarkLLM, MarkDiffusion) funnels into the same-config-only caveat, and every out-of-scope class funnels into the residual-risk statement in the report.
- The repo contains none of the scripts the docs name (`clean_file.py`, `clean_image.py`, `audit_dir.py`, …); they live in the upstream `watermarks-remover` service. Those nodes are external references, not files in this repo.
