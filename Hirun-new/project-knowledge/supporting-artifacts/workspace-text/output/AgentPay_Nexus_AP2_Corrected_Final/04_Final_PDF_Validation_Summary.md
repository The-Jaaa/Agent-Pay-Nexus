# Final PDF Validation Summary

## Result

**PASS with an explicit AP2 architecture limitation.** The PDF is internally consistent with the corrected editable UML and preserves the intended report structure. Full AP2 conformance is not claimed because the concrete user credential or protected Agent Provider key and the local AP2 role mapping still require team or WSO2 confirmation.

## Structural validation

- Final PDF: 89 pages.
- Final PDF SHA-256: `55c5e5aed79a7816dceaffb17796ad7fa2160172a7ede79bc6d80fecbcb11059`.
- Final DOCX SHA-256: `6821028f618d5042c1eb1e8e2f436067fcbd38ab7432040c4d1c9df7608da5d7`.
- Page size: A4 portrait, with the existing A4 landscape page preserved.
- Appendix C captions: Figures C.1 through C.25 are all present.
- Editable UML: five combined draw.io files, five pages each, for a total of 25 diagrams.
- Corrected exports: 11 PNG files and 11 single-page PDF files.
- Reference [6]: pinned AP2 v0.2.0 URL present; mutable `blob/main` URL absent.
- Old incorrect operation wording such as `CheckoutMandate.signByMerchant()` and `PaymentMandate.signByWallet()` is absent from the corrected editable UML.

## Preservation validation

- Baseline PDF SHA-256: `11e9cfc0d6ac96d164f36139a9d90d4db6cd2a4f32069bb4cf7a0b155f63a2f6`.
- Baseline DOCX SHA-256: `0e1278082c63d8b0751cdd5408bde1ff957adb54fa5fec2147317570b6f72060`.
- Both baseline hashes match their pre-edit values, confirming the originals were not overwritten.
- The DOCX paragraph count remains 920. Exactly 14 paragraph texts changed.
- The DOCX media count remains 73. Exactly 11 intended diagram images changed; all other media are byte-identical.
- Individual contribution text remains unchanged.

## Visual validation

The final PDF was rendered to 89 PNG pages. The changed report passages, Reference [6], and every corrected Appendix C page were inspected. The corrected diagrams are readable, remain inside their existing frames, and retain their captions and page numbers. No clipping, overlap, missing image, broken caption or unreadable glyph was found.

The longer corrections in Sections 4.3 and 7.3 caused expected text flow onto the following pages. The Table of Contents consequently updates Section 4.5 from page 11 to page 12. No chapter or appendix was added or removed. Very small raster differences on pages 62, 70, 71 and 72 came from Word PDF re-export; their extracted text is unchanged and their source media objects are byte-identical.

## Technical consistency check

- Merchant: signs the Checkout JWT and verifies the CheckoutMandate.
- Shopping Agent: assembles Checkout and Payment Mandate content and coordinates the human-present flow.
- Wallet Trusted Surface: displays exact terms, obtains explicit approval and obtains user-authorized signatures.
- PaymentMandate: verified by the relevant payment-side roles without assigning those AP2 roles to the Wallet or Mock Bank without evidence.
- Human-present workflow: preserved.
- Remaining credential, key custody and role-composition decisions: explicitly flagged for confirmation.

