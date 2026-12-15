import {train} from "./engine.js";
onmessage = async ({data:{source,mode}}) => {
  try {
    const start = performance.now();
    const report = await train(source, mode);
    postMessage({report, elapsed:performance.now()-start});
  } catch (e) {
    postMessage({error:e instanceof Error ? e.message : String(e)});
  }
};
