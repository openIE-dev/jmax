import {chromium} from 'playwright';
import {access} from './access.mjs';
const browser=await chromium.launch();
try{await access(browser,process.env.BASE_URL||'https://charlot-lang.dev')}
finally{await browser.close()}
