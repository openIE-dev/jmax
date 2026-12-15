import {chromium} from 'playwright';
import {projectEditor} from './project-editor.mjs';

const home=process.env.BASE_URL||'https://charlot-lang.dev';
const browser=await chromium.launch();
try{
 for(const width of [390,1350])await projectEditor(browser,home,width);
}finally{await browser.close()}
