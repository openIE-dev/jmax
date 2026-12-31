import {protections} from './protections.mjs';
import {studio} from './studio.mjs';
import {chromium} from 'playwright';
const home='https://charlot-lang.dev';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
try{
 console.log('Chromium',browser.version());
 await protections(browser,home);
 await Promise.all([390,1350].map(width=>studio(browser,home,width)));
 console.log('PASS independent Studio');
}finally{await browser.close()}
