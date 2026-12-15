import {chromium} from 'playwright';
import {study} from './study.mjs';
const browser=await chromium.launch();
try{
 for(const width of [390,1350])await study(browser,process.env.BASE_URL||'https://charlot-lang.dev',width);
}finally{await browser.close()}
