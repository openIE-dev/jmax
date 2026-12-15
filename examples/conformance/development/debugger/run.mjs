import {chromium} from 'playwright';
import {debugStudio} from './debug.mjs';
const browser=await chromium.launch();
try{
 for(const width of [390,1350])await debugStudio(browser,process.env.BASE_URL||'https://charlot-lang.dev',width);
}finally{await browser.close()}
