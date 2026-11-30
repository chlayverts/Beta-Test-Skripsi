from __future__ import annotations
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs' / 'evaluation'
FIG = OUT / 'figures'
OUT.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
ocr = pd.read_csv(ROOT / 'backend/eval/results/ocr_summary.csv')
ex = pd.read_csv(ROOT / 'backend/eval/extraction_results/extraction_summary.csv')

# Preserve actual rows while adding readable labels; PaddleOCR remains unavailable because errors=60.
ocr_out = ocr.rename(columns={'mean_cer':'CER rata-rata','mean_wer':'WER rata-rata','median_elapsed_ms':'Median waktu (ms)','documents':'Dokumen','errors':'Error'})
ocr_out.to_csv(OUT / 'ocr_summary_bab4.csv', index=False)
ex_agg = ex.groupby(['method','prompt_version'], dropna=False).agg(macro_f1=('f1','mean'), exact_match_rate=('exact_match_rate','first'), mean_elapsed_ms=('mean_elapsed_ms','first'), errors=('errors','sum')).reset_index()
ex_agg['label'] = ex_agg.apply(lambda r: 'Regex' if r['method']=='regex' else f"LLM {r['prompt_version'].replace('_',' ')}", axis=1)
ex_agg.to_csv(OUT / 'extraction_summary_bab4.csv', index=False)

# Markdown tables use only numbers from source CSVs.
lines=['# Ringkasan Evaluasi untuk Bab 4','', '## OCR', '', ocr_out.to_markdown(index=False), '', 'Catatan: baris PaddleOCR memiliki 60 error dan metrik kosong; runtime PaddlePaddle mengalami SIGSEGV pada sandbox sehingga tidak ada angka yang diimputasi.', '', '## Ekstraksi', '', ex_agg[['label','macro_f1','exact_match_rate','mean_elapsed_ms','errors']].rename(columns={'label':'Metode','macro_f1':'Macro-F1','exact_match_rate':'Exact match rate','mean_elapsed_ms':'Rata-rata waktu (ms)','errors':'Error'}).to_markdown(index=False), '', 'Macro-F1 dihitung sebagai rata-rata F1 seluruh field pada CSV detail. Exact match rate dan waktu proses diambil dari summary aktual per metode/prompt.']
(OUT / 'evaluation_summary.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')

plt.style.use('seaborn-v0_8-whitegrid')
fig, axes = plt.subplots(1,2,figsize=(12,4.8), dpi=160)
valid = ocr[ocr['mean_cer'].notna()].copy()
axes[0].bar(['Tesseract\nTanpa prep','Tesseract\nDengan prep'], valid['mean_cer'], color=['#8ba4bf','#087f73'])
axes[0].set_title('OCR — CER rata-rata (lebih rendah lebih baik)'); axes[0].set_ylabel('CER'); axes[0].set_ylim(0, max(valid['mean_cer'])*1.25)
for i,v in enumerate(valid['mean_cer']): axes[0].text(i,v+0.01,f'{v:.3f}',ha='center',fontweight='bold')
axes[1].bar(ex_agg['label'], ex_agg['macro_f1'], color=['#8ba4bf','#087f73','#4ea89c','#d99b35'])
axes[1].set_title('Ekstraksi — Macro-F1 per metode'); axes[1].set_ylabel('Macro-F1'); axes[1].set_ylim(0,1.05); axes[1].tick_params(axis='x',rotation=18)
for i,v in enumerate(ex_agg['macro_f1']): axes[1].text(i,v+0.02,f'{v:.3f}',ha='center',fontweight='bold',fontsize=9)
fig.suptitle('Evaluasi PO sintetis — 60 dokumen',fontweight='bold'); fig.tight_layout(); fig.savefig(FIG/'evaluation_comparison.png',bbox_inches='tight'); plt.close(fig)
print('EVALUATION_REPORT_OK')
print(ex_agg[['label','macro_f1','exact_match_rate','mean_elapsed_ms']].to_string(index=False))
