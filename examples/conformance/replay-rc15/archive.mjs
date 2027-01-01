import {writeFileSync} from 'node:fs';
import {historyBundle} from './src/history/bundle.mjs';
const {lock,program}=historyBundle();
console.log(lock);
writeFileSync("examples/conformance/development/history/jmax-replay.mjs",program);
