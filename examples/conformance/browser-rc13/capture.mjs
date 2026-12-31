import {chromium} from 'playwright';
import {profiles} from './profiles.mjs';
import {copyFileSync} from 'node:fs';
const browser=await chromium.launch();
try{
 for(const n of ['first','second','third']){
  await profiles(browser,'https://charlot-lang.dev',390);
  copyFileSync('profile-notebook-390.json',n+'.json');
 }
}finally{await browser.close()}
