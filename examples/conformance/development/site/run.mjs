import {chromium} from 'playwright';
import {siteStudy} from './site.mjs';

const browser=await chromium.launch();
try{
 for(const width of [390,1350])await siteStudy(browser,process.env.BASE_URL||'https://charlot-lang.dev',width)
}finally{await browser.close()}
