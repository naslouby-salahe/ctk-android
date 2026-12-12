# RESUME
State: COMPLETE. Delivered chapter/CTK-Android_Chapter.docx sha256 65b747a45774da45fbf947001d7c7883cceb0417cd4935f915e604c04eae17ef (= staging/FINAL_CANDIDATE.docx = staging/pass7.docx).
To rebuild: scripts/pipeline.sh NAME (ltx_ir → render_cites → build_docx → finalize → Word render → PNGs); tune floats: scripts/tune_floats.py; TIFFs: scripts/make_tiffs.py.
Verify: scripts/manifest.py verify; audit_g1.py / audit_pdf_text.py / audit_g3g4_refs.py / audit_integrity.py / audit_compliance.py / audit_refs_inventory.py.
Word render: scripts/word_render.sh IN.docx OUT.pdf (host MS Word via PowerShell COM, UNC paths).
Nothing committed or pushed. Remaining work is author-side: see COMPLIANCE_CHECKLIST.md.
