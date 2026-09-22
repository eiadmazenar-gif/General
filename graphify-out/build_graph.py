#!/usr/bin/env python3
"""Build a knowledge graph of the repository.

The repo holds a single vendored skill (skills/remove-ai-marks): prose docs,
no code. Entities and relations are extracted from those docs by hand and
listed below; this script validates them, computes stats, and writes
graph.json, graph.html and GRAPH_REPORT.md next to itself.

Re-run with:  python3 graphify-out/build_graph.py
"""
import json
from collections import Counter, defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parent
SK = "skills/remove-ai-marks"
R = f"{SK}/references"

CLUSTERS = {
    "docs": "Skill & documents",
    "api": "HTTP service API",
    "text": "Text marks (Layer A / B)",
    "files": "File & container metadata",
    "media": "Pixel / audio / video",
    "verify": "Detection & harnesses",
    "vendor": "Vendors & policy",
    "scope": "Ethics & out of scope",
}

# id: (label, type, cluster, source file)
NODES = {
    # documents
    "skill": ("SKILL.md (remove-ai-marks)", "document", "docs", f"{SK}/SKILL.md"),
    "notice": ("NOTICE.md", "document", "docs", f"{SK}/NOTICE.md"),
    "ref_classes": ("mark-classes.md", "document", "docs", f"{R}/mark-classes.md"),
    "ref_vendor": ("vendor-notes.md", "document", "docs", f"{R}/vendor-notes.md"),
    "ref_matrix": ("removal-matrix.md", "document", "docs", f"{R}/removal-matrix.md"),
    "ref_ethics": ("ethics.md", "document", "docs", f"{R}/ethics.md"),
    "ref_claude": ("how-claude-marks.md", "document", "docs", f"{R}/how-claude-marks.md"),
    "ref_md": ("markdiffusion.md", "document", "docs", f"{R}/markdiffusion.md"),
    "upstream": ("guillaumemeyer/watermarks-remover (MIT)", "repository", "docs", f"{SK}/NOTICE.md"),
    "thin_client": ("Thin-client design", "concept", "docs", f"{SK}/SKILL.md"),
    "workflow": ("Workflow: classify → inspect → clean → Layer B → report", "process", "docs", f"{SK}/SKILL.md"),
    "report": ("Honest report", "process", "docs", f"{SK}/SKILL.md"),
    # service / API
    "service": ("Cleaning HTTP service", "service", "api", f"{SK}/SKILL.md"),
    "env_url": ("WATERMARKS_SERVICE_URL", "config", "api", f"{SK}/SKILL.md"),
    "env_key": ("WATERMARKS_SERVER_API_KEY", "config", "api", f"{SK}/SKILL.md"),
    "ep_health": ("GET /health", "endpoint", "api", f"{SK}/SKILL.md"),
    "ep_caps": ("GET /capabilities", "endpoint", "api", f"{SK}/SKILL.md"),
    "ep_openapi": ("GET /openapi.json", "endpoint", "api", f"{SK}/SKILL.md"),
    "ep_inspect": ("POST /inspect", "endpoint", "api", f"{SK}/SKILL.md"),
    "ep_detect": ("POST /detect", "endpoint", "api", f"{SK}/SKILL.md"),
    "ep_clean": ("POST /clean", "endpoint", "api", f"{SK}/SKILL.md"),
    "deploy": ("docker compose / make serve / GHCR", "deployment", "api", f"{SK}/SKILL.md"),
    "audit_dir": ("audit_dir.py (exit 0/1/2/3)", "script", "api", f"{SK}/SKILL.md"),
    "opt_strategy": ("option: strategy", "option", "api", f"{SK}/SKILL.md"),
    "opt_deep": ("option: deep_images", "option", "api", f"{SK}/SKILL.md"),
    "opt_attach": ("option: clean_attachments", "option", "api", f"{SK}/SKILL.md"),
    "opt_pixel": ("option: remove_pixel", "option", "api", f"{SK}/SKILL.md"),
    "opt_audio": ("option: remove_audio_watermark", "option", "api", f"{SK}/SKILL.md"),
    "opt_detect": ("option: detect_before / detect_after", "option", "api", f"{SK}/SKILL.md"),
    "opt_text": ("options: nfkc / aggressive_homoglyphs", "option", "api", f"{SK}/SKILL.md"),
    "strategy_cfg": ("config/clean_strategy.json", "config", "api", f"{SK}/SKILL.md"),
    # text marks
    "unicode": ("Edit-based marks (invisible Unicode)", "mark_class", "text", f"{R}/mark-classes.md"),
    "statistical": ("Statistical token-sampling marks", "mark_class", "text", f"{R}/mark-classes.md"),
    "layer_a": ("Layer A (Unicode hygiene)", "layer", "text", f"{SK}/SKILL.md"),
    "layer_b": ("Layer B (statistical rewrite)", "layer", "text", f"{SK}/SKILL.md"),
    "loadbearing": ("Load-bearing invisibles preserved", "concept", "text", f"{R}/mark-classes.md"),
    "clean_text": ("clean_text.py / inspect_text.py", "script", "text", f"{R}/removal-matrix.md"),
    "rewrite_text": ("rewrite_text.py", "script", "text", f"{R}/removal-matrix.md"),
    "t_paraphrase": ("tactic: paraphrase", "tactic", "text", f"{R}/removal-matrix.md"),
    "t_humanize": ("tactic: humanize", "tactic", "text", f"{R}/removal-matrix.md"),
    "t_back": ("tactic: back-translate", "tactic", "text", f"{R}/removal-matrix.md"),
    "t_struct": ("tactic: structural", "tactic", "text", f"{R}/removal-matrix.md"),
    "t_code": ("tactic: code", "tactic", "text", f"{R}/removal-matrix.md"),
    "t_mlm": ("tactic: mlm (roberta-large)", "tactic", "text", f"{SK}/SKILL.md"),
    "nonorigin": ("Rewrite with non-origin model", "rule", "text", f"{R}/vendor-notes.md"),
    "stylometry": ("Stylometry scorer (score_stylometry.py)", "detector", "text", f"{R}/removal-matrix.md"),
    "token_by_token": ("Production marks are token-by-token", "concept", "text", f"{R}/removal-matrix.md"),
    # files
    "c2pa_hard": ("Hard-bound C2PA / Content Credentials", "mark_class", "files", f"{R}/mark-classes.md"),
    "ai_meta": ("AI metadata (EXIF / XMP / props)", "mark_class", "files", f"{R}/mark-classes.md"),
    "clean_file": ("clean_file.py", "script", "files", f"{R}/removal-matrix.md"),
    "clean_image": ("clean_image.py", "script", "files", f"{R}/removal-matrix.md"),
    "av_meta": ("av_meta.py (clean_av)", "script", "files", f"{R}/removal-matrix.md"),
    "f_images": ("Images: PNG/JPEG/WebP/AVIF/HEIC/GIF/TIFF/BMP", "format", "files", f"{R}/removal-matrix.md"),
    "f_pdf": ("PDF", "format", "files", f"{R}/removal-matrix.md"),
    "f_office": ("DOCX / XLSX / PPTX / ODT / EPUB", "format", "files", f"{R}/removal-matrix.md"),
    "f_web": ("HTML / Markdown / SVG", "format", "files", f"{R}/removal-matrix.md"),
    "f_tex": ("TeX / LTX (source-level)", "format", "files", f"{SK}/SKILL.md"),
    "f_av": ("WAV / MP3 / MP4 / MOV", "format", "files", f"{R}/removal-matrix.md"),
    "exiftool": ("exiftool", "tool", "files", f"{SK}/SKILL.md"),
    "qpdf": ("qpdf", "tool", "files", f"{SK}/SKILL.md"),
    "ghostscript": ("ghostscript", "tool", "files", f"{SK}/SKILL.md"),
    "c2patool": ("c2patool", "tool", "files", f"{SK}/SKILL.md"),
    "naming_field": ("Naming-field rule for metadata values", "rule", "files", f"{R}/mark-classes.md"),
    # media
    "pixel": ("Pixel-domain image watermarks", "mark_class", "media", f"{R}/mark-classes.md"),
    "trustmark": ("TrustMark video watermark", "mark_class", "media", f"{R}/removal-matrix.md"),
    "audio_wm": ("Audio watermarks (silentcipher/AudioSeal/WavMark)", "mark_class", "media", f"{R}/removal-matrix.md"),
    "ctrlregen": ("CtrlRegen (noai-watermark)", "backend", "media", f"{R}/vendor-notes.md"),
    "diffpure": ("DiffusionPurification", "backend", "media", f"{R}/markdiffusion.md"),
    "ffmpeg": ("ffmpeg", "tool", "media", f"{SK}/SKILL.md"),
    "treering": ("Tree-Ring-class schemes", "scheme", "media", f"{R}/markdiffusion.md"),
    # verification
    "markllm": ("MarkLLM harness (detect_text_watermark.py)", "harness", "verify", f"{R}/vendor-notes.md"),
    "markdiffusion": ("MarkDiffusion harness (THU-BPM)", "harness", "verify", f"{R}/markdiffusion.md"),
    "revsynthid": ("reverse-SynthID scorer", "detector", "verify", f"{R}/vendor-notes.md"),
    "claude_det": ("claude-text detector (not yet public)", "detector", "verify", f"{SK}/SKILL.md"),
    "same_config": ("Same-config-only caveat", "concept", "verify", f"{R}/markdiffusion.md"),
    "kgw": ("Kirchenbauer (KGW) green-list", "scheme", "verify", f"{R}/vendor-notes.md"),
    # vendors
    "anthropic": ("Anthropic / Claude", "vendor", "vendor", f"{R}/vendor-notes.md"),
    "google": ("Google Gemini / SynthID", "vendor", "vendor", f"{R}/vendor-notes.md"),
    "openai": ("OpenAI / ChatGPT", "vendor", "vendor", f"{R}/vendor-notes.md"),
    "openllm": ("Open-weight LLMs", "vendor", "vendor", f"{R}/vendor-notes.md"),
    "synthid_text": ("SynthID-Text (Tournament sampling)", "scheme", "vendor", f"{R}/vendor-notes.md"),
    "euai": ("EU AI Act Art. 50(2)", "regulation", "vendor", f"{R}/how-claude-marks.md"),
    "twolayer": ("Industry two-layer model (C2PA + SynthID)", "concept", "vendor", f"{R}/vendor-notes.md"),
    # scope / ethics
    "ethics": ("Intended use: own content only", "policy", "scope", f"{R}/ethics.md"),
    "soft_binding": ("C2PA soft binding", "out_of_scope", "scope", f"{R}/mark-classes.md"),
    "backdoor": ("Data-driven / backdoor marks", "out_of_scope", "scope", f"{R}/mark-classes.md"),
    "synthid_media": ("SynthID audio/video", "out_of_scope", "scope", f"{R}/removal-matrix.md"),
    "residual": ("Residual risk (no 'undetectable' claim)", "concept", "scope", f"{R}/ethics.md"),
}

# (source, target, relation, source file)
S, M, C, V, E, CL, MD, N = (f"{SK}/SKILL.md", f"{R}/removal-matrix.md", f"{R}/mark-classes.md",
                            f"{R}/vendor-notes.md", f"{R}/ethics.md", f"{R}/how-claude-marks.md",
                            f"{R}/markdiffusion.md", f"{SK}/NOTICE.md")
EDGES = [
    # document structure
    ("skill", "ref_classes", "references", S), ("skill", "ref_vendor", "references", S),
    ("skill", "ref_matrix", "references", S), ("skill", "ref_ethics", "references", S),
    ("skill", "ref_claude", "references", S), ("skill", "ref_md", "references", S),
    ("notice", "upstream", "vendored_from", N), ("skill", "notice", "licensed_by", N),
    ("ref_claude", "ref_vendor", "references", CL), ("ref_claude", "ref_classes", "references", CL),
    ("ref_vendor", "ref_md", "references", V),
    ("skill", "thin_client", "follows", S), ("skill", "workflow", "defines", S),
    ("workflow", "report", "ends_with", S), ("report", "residual", "states", S),
    ("report", "ethics", "includes", S), ("ref_ethics", "ethics", "defines", E),
    ("ref_ethics", "residual", "defines", E),
    ("ref_classes", "unicode", "defines", C), ("ref_classes", "statistical", "defines", C),
    ("ref_classes", "c2pa_hard", "defines", C), ("ref_classes", "pixel", "defines", C),
    ("ref_classes", "backdoor", "defines", C), ("ref_classes", "soft_binding", "defines", C),
    ("ref_matrix", "layer_b", "lists_tactics_for", M), ("ref_md", "markdiffusion", "documents", MD),
    ("ref_claude", "anthropic", "documents", CL), ("ref_vendor", "twolayer", "describes", V),
    # service & API
    ("thin_client", "service", "delegates_to", S), ("service", "upstream", "lives_in", N),
    ("env_url", "service", "locates", S), ("env_key", "service", "authenticates", S),
    ("deploy", "service", "starts", S),
    ("service", "ep_health", "exposes", S), ("service", "ep_caps", "exposes", S),
    ("service", "ep_openapi", "exposes", S), ("service", "ep_inspect", "exposes", S),
    ("service", "ep_detect", "exposes", S), ("service", "ep_clean", "exposes", S),
    ("service", "audit_dir", "ships", S),
    ("workflow", "ep_health", "step_0_check", S), ("workflow", "ep_inspect", "step_2", S),
    ("workflow", "ep_clean", "step_3", S), ("workflow", "layer_b", "step_4_always_offer", S),
    ("ep_caps", "ctrlregen", "reports", S), ("ep_caps", "diffpure", "reports", S),
    ("ep_caps", "markllm", "reports", S), ("ep_caps", "revsynthid", "reports", S),
    ("ep_caps", "claude_det", "reports", S), ("ep_caps", "exiftool", "reports", S),
    ("ep_caps", "qpdf", "reports", S), ("ep_caps", "ghostscript", "reports", S),
    ("ep_caps", "c2patool", "reports", S), ("ep_caps", "ffmpeg", "reports", S),
    ("ep_caps", "stylometry", "reports", S),
    ("ep_clean", "opt_strategy", "accepts", S), ("ep_clean", "opt_deep", "accepts", S),
    ("ep_clean", "opt_attach", "accepts", S), ("ep_clean", "opt_pixel", "accepts", S),
    ("ep_clean", "opt_audio", "accepts", S), ("ep_clean", "opt_detect", "accepts", S),
    ("ep_clean", "opt_text", "accepts", S),
    ("opt_strategy", "strategy_cfg", "defaults_from", S), ("opt_strategy", "layer_b", "configures", S),
    ("opt_deep", "ghostscript", "requires", S), ("opt_deep", "f_pdf", "applies_to", S),
    ("opt_attach", "qpdf", "requires", S), ("opt_attach", "f_pdf", "applies_to", S),
    ("opt_pixel", "ctrlregen", "selects", S), ("opt_pixel", "diffpure", "selects", S),
    ("opt_audio", "audio_wm", "targets", S), ("opt_audio", "ffmpeg", "requires", S),
    ("opt_detect", "ep_detect", "inlines", S), ("opt_text", "layer_a", "tunes", S),
    ("ep_detect", "markllm", "uses", S), ("ep_detect", "revsynthid", "uses", S),
    ("ep_detect", "claude_det", "uses", S),
    ("ep_clean", "layer_a", "runs", S), ("ep_clean", "clean_file", "runs", S),
    ("ep_clean", "clean_image", "runs", S), ("ep_clean", "av_meta", "runs", S),
    ("ep_clean", "layer_b", "runs_for_plain_text", S),
    # text layers
    ("layer_a", "unicode", "removes", C), ("layer_b", "statistical", "reduces", C),
    ("layer_a", "clean_text", "implemented_by", M), ("layer_a", "loadbearing", "preserves", C),
    ("layer_b", "rewrite_text", "implemented_by", M),
    ("layer_b", "t_paraphrase", "tactic", M), ("layer_b", "t_humanize", "tactic", M),
    ("layer_b", "t_back", "tactic", M), ("layer_b", "t_struct", "tactic", M),
    ("layer_b", "t_code", "tactic", M), ("layer_b", "t_mlm", "tactic", S),
    ("layer_b", "nonorigin", "follows", V), ("layer_b", "layer_a", "followed_by", M),
    ("layer_b", "residual", "leaves", S), ("token_by_token", "layer_b", "keeps_effective", M),
    ("statistical", "kgw", "instance", C), ("statistical", "synthid_text", "instance", C),
    ("stylometry", "statistical", "scores_cadence_of", M),
    ("rewrite_text", "markllm", "verifies_with", M),
    # files
    ("clean_file", "c2pa_hard", "strips", M), ("clean_file", "ai_meta", "strips", M),
    ("clean_image", "c2pa_hard", "strips", M), ("clean_image", "ai_meta", "strips", M),
    ("av_meta", "c2pa_hard", "strips", M),
    ("clean_image", "f_images", "handles", M), ("clean_file", "f_pdf", "handles", M),
    ("clean_file", "f_office", "handles", M), ("clean_file", "f_web", "handles", M),
    ("clean_file", "f_tex", "handles", S), ("av_meta", "f_av", "handles", M),
    ("clean_file", "exiftool", "prefers", M), ("clean_image", "exiftool", "optional", M),
    ("f_pdf", "qpdf", "needs", S), ("f_pdf", "exiftool", "needs", S),
    ("c2patool", "c2pa_hard", "inspects", CL), ("clean_file", "naming_field", "applies", C),
    ("clean_file", "layer_a", "also_runs", S), ("f_tex", "f_pdf", "compiled_output_needs_separate_clean", S),
    ("c2pa_hard", "twolayer", "layer_1_of", V),
    # media
    ("clean_image", "ctrlregen", "remove_pixel", M), ("clean_image", "diffpure", "remove_pixel", M),
    ("ctrlregen", "pixel", "removes", M), ("diffpure", "pixel", "removes", M),
    ("diffpure", "treering", "targets", M), ("ctrlregen", "trustmark", "per_frame_removes", M),
    ("diffpure", "trustmark", "per_frame_removes", M), ("ffmpeg", "trustmark", "demux_remux", M),
    ("audio_wm", "f_av", "found_in", M), ("pixel", "twolayer", "layer_2_of", V),
    # verification
    ("markdiffusion", "diffpure", "provides", MD), ("markdiffusion", "treering", "detects", MD),
    ("markdiffusion", "same_config", "limited_by", MD), ("markllm", "same_config", "limited_by", V),
    ("markllm", "kgw", "reproduces", V), ("markllm", "synthid_text", "reimplements", V),
    ("revsynthid", "google", "surrogate_for", V), ("claude_det", "anthropic", "pending_from", S),
    # vendors
    ("anthropic", "statistical", "uses", V), ("anthropic", "c2pa_hard", "uses", V),
    ("anthropic", "euai", "complies_with", CL), ("google", "synthid_text", "created", V),
    ("google", "pixel", "uses", V), ("openai", "c2pa_hard", "uses", V),
    ("openai", "statistical", "possibly_uses", V), ("openllm", "kgw", "uses", V),
    ("nonorigin", "anthropic", "avoid_if_origin", V), ("nonorigin", "google", "avoid_if_origin", V),
    ("nonorigin", "openai", "avoid_if_origin", V), ("nonorigin", "openllm", "prefers", V),
    ("euai", "twolayer", "frames", V),
    # scope
    ("soft_binding", "c2pa_hard", "survives_strip_of", C), ("soft_binding", "twolayer", "part_of", V),
    ("synthid_media", "google", "from", M), ("residual", "soft_binding", "includes", E),
    ("residual", "synthid_media", "includes", E), ("residual", "backdoor", "includes", E),
]


def main():
    for s, t, *_ in EDGES:
        for n in (s, t):
            if n not in NODES:
                raise SystemExit(f"edge references unknown node {n!r}")

    deg = Counter()
    nbrs = defaultdict(set)
    for s, t, *_ in EDGES:
        deg[s] += 1; deg[t] += 1
        nbrs[s].add(t); nbrs[t].add(s)
    orphans = [n for n in NODES if deg[n] == 0]

    nodes = [{"id": k, "label": v[0], "type": v[1], "community": v[2],
              "community_label": CLUSTERS[v[2]], "source_file": v[3], "degree": deg[k]}
             for k, v in NODES.items()]
    links = [{"source": s, "target": t, "relation": r, "source_file": f} for s, t, r, f in EDGES]
    graph = {"directed": True, "communities": CLUSTERS, "nodes": nodes, "links": links}
    (OUT / "graph.json").write_text(json.dumps(graph, indent=2) + "\n")

    # d3 is inlined so graph.html works offline; vendored copy lives next to this script
    html = (OUT / "graph.template.html").read_text()
    html = html.replace("/*__D3__*/", (OUT / "d3.v7.min.js").read_text().replace("</script", "<\\/script"))
    (OUT / "graph.html").write_text(html.replace("/*__GRAPH__*/null", json.dumps(graph)))

    # bridges: nodes with neighbours in the most other communities
    bridge = sorted(NODES, key=lambda n: (-len({NODES[m][2] for m in nbrs[n]} - {NODES[n][2]}), -deg[n]))[:8]
    cross = Counter()
    for s, t, *_ in EDGES:
        a, b = NODES[s][2], NODES[t][2]
        if a != b:
            cross[tuple(sorted((a, b)))] += 1

    L = lambda n: NODES[n][0]
    lines = [
        "# Graph report — eiadmazenar-gif/General", "",
        "Knowledge graph of the repository's only content, the vendored "
        "`skills/remove-ai-marks` skill (8 Markdown files, no code). "
        "Entities and relations were extracted from the prose by hand and are "
        "listed in `build_graph.py`; every edge records the file it came from.", "",
        f"- **Nodes:** {len(nodes)}  ·  **Edges:** {len(links)}  ·  **Communities:** {len(CLUSTERS)}  ·  **Orphans:** {len(orphans)}",
        "- **Files:** `graph.json` (data), `graph.html` (interactive view), this report.", "",
        "## Hub nodes (highest degree)", "",
        "| Node | Type | Community | Degree |", "| --- | --- | --- | --- |",
    ]
    for n, d in deg.most_common(12):
        lines.append(f"| {L(n)} | {NODES[n][1]} | {CLUSTERS[NODES[n][2]]} | {d} |")
    lines += ["", "## Communities", ""]
    for c, name in CLUSTERS.items():
        members = sorted((n for n in NODES if NODES[n][2] == c), key=lambda n: -deg[n])
        lines.append(f"**{name}** ({len(members)}): " + ", ".join(L(n) for n in members))
        lines.append("")
    lines += ["## Bridges (nodes linking the most communities)", ""]
    for n in bridge:
        others = sorted({CLUSTERS[NODES[m][2]] for m in nbrs[n]} - {CLUSTERS[NODES[n][2]]})
        lines.append(f"- **{L(n)}** → {', '.join(others)}")
    lines += ["", "## Strongest cross-community links", ""]
    for (a, b), k in cross.most_common(8):
        lines.append(f"- {CLUSTERS[a]} ↔ {CLUSTERS[b]}: {k} edges")
    lines += [
        "", "## Observations", "",
        "- `POST /clean` and `GET /capabilities` are the structural centre: the skill is a thin client, "
        "so almost every capability is reached through the external service, and `/capabilities` gates "
        "which backends the agent may promise.",
        "- Layer B (statistical rewrite) is the highest-degree node: it ties the text cluster to the API "
        "(`strategy`, `/clean`), the workflow, and the residual-risk statement, since the docs call it "
        "best-effort rather than verifiable.",
        "- Every detection harness (MarkLLM, MarkDiffusion) funnels into the same-config-only caveat, and "
        "every out-of-scope class funnels into the residual-risk statement in the report.",
        "- The repo contains none of the scripts the docs name (`clean_file.py`, `clean_image.py`, "
        "`audit_dir.py`, …); they live in the upstream `watermarks-remover` service. Those nodes are "
        "external references, not files in this repo.",
    ]
    if orphans:
        lines += ["", "Orphans: " + ", ".join(orphans)]
    (OUT / "GRAPH_REPORT.md").write_text("\n".join(lines) + "\n")
    print(f"{len(nodes)} nodes, {len(links)} edges, {len(orphans)} orphans")


if __name__ == "__main__":
    main()
