import { chromium } from 'playwright';
import fs from 'node:fs';
const browser = await chromium.launch({headless:true, executablePath:'/usr/bin/chromium', args:['--no-sandbox']});
const page = await browser.newPage({viewport:{width:1440,height:900}, deviceScaleFactor:1});
const base='http://127.0.0.1:3000';
const out='../docs/screenshots'; fs.mkdirSync(out,{recursive:true});
await page.goto(`${base}/login`,{waitUntil:'networkidle'}); await page.screenshot({path:`${out}/01-login.png`,fullPage:true});
await page.evaluate(()=>{localStorage.setItem('po_demo','true');localStorage.setItem('po_user',JSON.stringify({nama:'Admin Pengadaan',role:'admin'}));});
const routes=[['/dashboard','02-dashboard.png'],['/upload','03-upload.png'],['/purchase-orders/po-2','04-review.png'],['/purchase-orders','05-purchase-orders.png']];
for(const [route,file] of routes){await page.goto(base+route,{waitUntil:'networkidle'});await page.waitForTimeout(350);await page.screenshot({path:`${out}/${file}`,fullPage:true});}
await browser.close();
console.log('SCREENSHOTS_OK', routes.length+1);
