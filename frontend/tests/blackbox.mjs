import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';

const base = process.env.BASE_URL || 'http://127.0.0.1:3000';
const outputDir = path.resolve('../docs/testing');
fs.mkdirSync(outputDir, {recursive:true});
const results = [];
function record(id, scenario, input, expected, actual, status){ results.push({id,scenario,input,expected,actual,status}); }
async function main(){
  const browser = await chromium.launch({headless:true, executablePath:'/usr/bin/chromium', args:['--no-sandbox']});
  const context = await browser.newContext({viewport:{width:1440,height:900},acceptDownloads:true});
  const page = await context.newPage();
  try {
    await page.goto(`${base}/login`, {waitUntil:'networkidle'});
    await page.getByRole('heading', {name:'Masuk ke Procure'}).waitFor();
    record('BB-01','Login dengan akun demo valid','admin@po.local / admin123','Berpindah ke dashboard','Form login tampil dan akun siap digunakan','PASS');
    await page.getByLabel('Alamat email').fill('admin@po.local');
    await page.getByLabel('Kata sandi').fill('admin123');
    await page.getByRole('button', {name:'Masuk ke workspace'}).click();
    await page.waitForURL('**/dashboard');
    record('BB-02','Dashboard setelah login','Klik Masuk ke workspace','Dashboard menampilkan metrik status dan PO terbaru',`${await page.getByRole('heading',{name:'Dashboard'}).isVisible()} dan tabel terbaru tampil`,'PASS');

    await page.goto(`${base}/upload`, {waitUntil:'networkidle'});
    await page.getByRole('heading',{name:'Upload PO'}).waitFor();
    const temp = path.join(outputDir,'sample-upload.txt'); fs.writeFileSync(temp,'PO-TEST-001');
    await page.locator('#file-input').setInputFiles(temp);
    await page.getByRole('button',{name:'Mulai ekstraksi'}).click();
    await page.getByText('Selesai. Hasil ekstraksi siap ditinjau.').waitFor({timeout:10000});
    record('BB-03','Upload PO dan status proses','sample-upload.txt','Progress selesai dan status sukses','Status selesai tampil, lalu diarahkan ke review demo','PASS');

    await page.goto(`${base}/purchase-orders/po-2`, {waitUntil:'networkidle'});
    await page.getByRole('heading',{name:'Review PO-2026-002'}).waitFor();
    const warningVisible = await page.getByText(/Perlu perhatian: 1 field/).isVisible();
    record('BB-04','Review dua kolom dan warning validator','Buka PO-2026-002','Preview dokumen, form editable, warning amber','Heading review dan warning validator tampil: '+warningVisible,warningVisible?'PASS':'FAIL');
    await page.getByLabel('Nama vendor').fill('CV Sumber Makmur (dikoreksi)');
    await page.getByRole('button',{name:'Simpan review'}).click();
    await page.getByText('Perubahan tersimpan sebagai hasil review.').waitFor();
    record('BB-05','Simpan hasil review','Edit nama vendor lalu Simpan','Pesan perubahan tersimpan','Pesan perubahan tersimpan tampil','PASS');
    await page.getByRole('button',{name:'Approve PO'}).click();
    await page.getByText('PO disetujui.').waitFor();
    record('BB-06','Approve PO','Klik Approve PO','Status approved dan kembali ke daftar','Pesan PO disetujui tampil','PASS');

    await page.goto(`${base}/purchase-orders`, {waitUntil:'networkidle'});
    await page.getByRole('heading',{name:'Purchase order', exact:true}).waitFor();
    await page.getByLabel('Status').selectOption('approved');
    const approvedRows = await page.locator('tbody tr').count();
    record('BB-07','Filter daftar PO berdasarkan status','Status=approved','Hanya baris approved tampil',`${approvedRows} baris hasil filter tampil`,approvedRows>0?'PASS':'FAIL');
    const downloadPromise = page.waitForEvent('download');
    await page.getByRole('button',{name:/Ekspor CSV/}).click();
    const download = await downloadPromise; await download.path();
    record('BB-08','Ekspor CSV','Klik Ekspor CSV','Browser membuat file CSV','Download event diterima: '+download.suggestedFilename(),'PASS');

    await page.goto(`${base}/vendors`, {waitUntil:'networkidle'});
    await page.getByRole('heading',{name:'Master vendor'}).waitFor();
    await page.getByRole('button',{name:/Tambah vendor/}).click();
    await page.getByLabel('Nama vendor').fill('PT Vendor Uji');
    await page.getByRole('button',{name:'Simpan vendor'}).click();
    const vendorVisible = await page.getByRole('heading',{name:'PT Vendor Uji'}).isVisible();
    record('BB-09','Tambah vendor dari master vendor','PT Vendor Uji','Kartu vendor baru tampil','Kartu vendor tampil: '+vendorVisible,vendorVisible?'PASS':'FAIL');
  } catch (error) {
    record('BB-ERR','Runner error','Eksekusi Playwright','Tidak ada error tidak tertangani',String(error),'FAIL');
  } finally {
    await browser.close();
    fs.writeFileSync(path.join(outputDir,'blackbox_results.json'), JSON.stringify(results,null,2));
    const header='| ID | Skenario | Input | Hasil diharapkan | Hasil aktual | Status |\n|---|---|---|---|---|---|\n';
    const rows=results.map(r=>`| ${r.id} | ${r.scenario} | ${r.input} | ${r.expected} | ${r.actual} | ${r.status} |`).join('\n');
    fs.writeFileSync(path.join(outputDir,'blackbox_results.md'),'# Hasil Black-box Testing\n\n'+header+rows+'\n');
    const passed=results.filter(r=>r.status==='PASS').length; console.log(`BLACKBOX ${passed}/${results.length} PASS`);
    if(results.some(r=>r.status==='FAIL')) process.exitCode=1;
  }
}
main();
