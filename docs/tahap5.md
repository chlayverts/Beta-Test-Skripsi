# Tahap 5 — Pengujian dan Evaluasi

Artefak pengujian black-box tersedia pada [`black_box_testing.md`](black_box_testing.md), sedangkan hasil mesin Playwright berada pada [`testing/blackbox_results.md`](testing/blackbox_results.md). Suite frontend mode demo menghasilkan 9/9 PASS. Pemeriksaan backend compile/import dan frontend build juga lulus; status integration database/provider dijelaskan sebagai gap, bukan PASS.

Kuesioner SUS standar Bahasa Indonesia berada pada [`sus_questionnaire.md`](sus_questionnaire.md). Template CSV Google Forms dan skrip skor tersedia pada [`sus_template.csv`](sus_template.csv) dan [`sus_score.py`](sus_score.py). Karena belum ada responden, skor SUS belum dihitung.

Tabel dan grafik evaluasi aktual berada pada direktori [`evaluation/`](evaluation/). `evaluation_summary.md` menyajikan angka dari CSV eksperimen sebelumnya dan `figures/evaluation_comparison.png` menyajikan perbandingan CER OCR serta macro-F1 ekstraksi. Diagram Mermaid use case, activity, sequence, dan arsitektur tersedia pada [`diagrams.md`](diagrams.md). Keterbatasan sistem ditulis pada [`limitations.md`](limitations.md).
