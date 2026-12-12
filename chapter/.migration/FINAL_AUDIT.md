# FINAL AUDIT — CTK-Android LaTeX → DOCX migration
Delivered: `/home/naslouby/Projects/ctk-android/chapter/CTK-Android_Chapter.docx`
sha256: `65b747a45774da45fbf947001d7c7883cceb0417cd4935f915e604c04eae17ef` (all final evidence bound to this hash; backup of the original: `.migration/backups/CTK-Android_Chapter.original.docx`, sha256 aad7817e…).

| Item | Result |
|---|---|
| Source integrity | MANIFEST OK (510 files) re-verified after delivery. Exception, on the author's explicit instruction of 2026-12-12: the AI Assistance Disclosure section was removed from latex/main.tex (2 lines) and latex/main.pdf was rebuilt; the manifest was regenerated afterwards (old one: backups/SOURCE_MANIFEST.before_ai_disclosure_removal.json). Text diff old→new main.pdf: only that section removed (page numbers move). Nothing else modified |
| Source word count | main.pdf, same extraction method: ~16,243 after removal (16,276 before; 33 words of disclosure); texcount of body text 13,012 (+157 headers, +123 captions; excludes tables and bibliography) |
| DOCX word count | same method 16,270 after removal; Word's own count 15,774; ≥10,000 incl. references |
| Unauthorized text changes | 0 |
| Unexplained discrepancies | 0 (87 diff ops / 88+115 differing tokens in G2, all explained: math-glyph tokenization, "Table N."/"Figure N." caption period, URL/DOI line wraps, one hyphenation) |
| Figures | 9 migrated (embedded 6.5 in, 600 dpi); 9 separate TIFFs in chapter/figures_submission/ (3960 px, 600 dpi, 6.6 in, LZW), pixel-identical to the embedded images |
| Tables | 8 native Word tables |
| Equations | 4 numbered display + 9 inline native OMML (13 objects); simple inline expressions typed as italic text |
| Citations | 50/50 in order |
| References | 31/31, 0 failed metadata checks; reference metadata changes: 0; inventory cross-check clean |
| Full visual audits | 5 (3 required), 59 pages each, the last (audit 5) after the last modification |
| Compliance audits | 3 (third independent, reopened official IGI pages) |
| DOCX integrity | zip OK, XML well-formed, content types and relationships resolve, no duplicate ids/media, no tracked changes/comments/hidden text/fields/footnotes, no external links, metadata blank (creator, lastModifiedBy), opens in Word 16.0 without repair prompt (COM open: compat mode 15, 0 revisions, 0 comments); OpenXML SDK validation not run (no dotnet in WSL; Word load is the acceptance test) |

AI-disclosure removal verified: 0 occurrences of "AI Assistance", "OpenAI" or "Codex" in the delivered DOCX, latex/main.tex, latex/sections/*.tex and the rebuilt latex/main.pdf (the stale unused latex/CTK-Android_Chapter.* files did not contain it). The migration's own audit records under .migration/ still quote the removed text as history.

**MIGRATION COMPLETE: yes.** **FULL SUBMISSION COMPLIANCE: NO** — see COMPLIANCE_CHECKLIST.md: 3 FAIL (AI-use statement absent after removal on author instruction — IGI requires one when AI tools were used; competing-interest statement; GitHub URL naming an author in the anonymized-review file), 10 AUTHOR ACTION, 5 UNVERIFIED. None can be fixed by migration without adding or changing manuscript content, which was prohibited.

Limits: Word is the rendering authority, but only one machine/version was available; page breaks may differ elsewhere. APA heading rules, DOI resolution and two image-guide rules (6.25–8.5 in width; 15-image advice) could not be verified against live official pages by the independent auditor (they come from the saved copy in sources/). WebFetch returned paraphrases, not verbatim quotes.
