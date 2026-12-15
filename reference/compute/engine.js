import init, {Trainer, cpu} from "./network_web.js";

let ready;
const bytes = 8 * 1024 * 1024;
const MAX_OUTPUT = 16 * 1024 * 1024;
const readable = e => e instanceof Error ? e.message : String(e);

function host(source, reason) {
  const report = JSON.parse(cpu(source));
  report.execution.api = "WebAssembly";
  if (reason) report.fallback = reason;
  return report;
}

async function openDevice() {
  const adapter = await navigator.gpu?.requestAdapter({powerPreference:"high-performance"});
  const info = adapter?.info;
  const name = [info?.vendor, info?.architecture, info?.device, info?.description].filter(Boolean).join(" ");
  if (!info || info.isFallbackAdapter !== false || !name ||
      /swiftshader|llvmpipe|lavapipe|software|basic render/i.test(name)) {
    throw Error("Hardware WebGPU adapter unavailable");
  }
  const device = await adapter.requestDevice();
  return {device, name};
}

async function dispatch(device, pipeline, trainer, count) {
  const rows = trainer.rows(), weights = trainer.weights();
  const size = 4 * count * (weights.length+1);
  const {maxStorageBufferBindingSize, maxBufferSize, maxComputeWorkgroupsPerDimension} = device.limits;
  if (!Number.isSafeInteger(size) || size > MAX_OUTPUT ||
      Math.max(size,rows.byteLength,weights.byteLength) > Math.min(maxBufferSize,maxStorageBufferBindingSize) ||
      Math.ceil(count / 64) > maxComputeWorkgroupsPerDimension) {
    throw Error("Network batch exceeds device limits");
  }
  const allocated = [];
  const buffer = (size,usage) => {
    const b = device.createBuffer({size,usage});
    allocated.push(b);
    return b;
  };
  const {STORAGE, COPY_DST, COPY_SRC, MAP_READ} = GPUBufferUsage;
  device.pushErrorScope("out-of-memory");
  device.pushErrorScope("validation");
  try {
    const x = buffer(rows.byteLength, STORAGE|COPY_DST);
    const w = buffer(weights.byteLength, STORAGE|COPY_DST);
    const y = buffer(size, STORAGE|COPY_SRC);
    const read = buffer(size, MAP_READ|COPY_DST);
    device.queue.writeBuffer(x,0,rows);
    device.queue.writeBuffer(w,0,weights);
    const group = device.createBindGroup({
      layout:pipeline.getBindGroupLayout(0),
      entries:[x,w,y].map((buffer,binding)=>({binding,resource:{buffer}}))
    });
    const cmd = device.createCommandEncoder();
    const pass = cmd.beginComputePass();
    pass.setPipeline(pipeline);
    pass.setBindGroup(0,group);
    pass.dispatchWorkgroups(Math.ceil(count/64));
    pass.end();
    cmd.copyBufferToBuffer(y,0,read,0,size);
    device.queue.submit([cmd.finish()]);
    await read.mapAsync(GPUMapMode.READ);
    trainer.accept(new Float32Array(read.getMappedRange()));
    read.unmap();
  } finally {
    for (const b of allocated) b.destroy();
    const err = (await Promise.all([device.popErrorScope(),device.popErrorScope()])).find(Boolean);
    if (err) throw Error(err.message);
  }
}

export async function train(source, mode = "auto") {
  if (!["cpu","auto","webgpu"].includes(mode)) throw Error("Unknown backend");
  if (typeof source!=="string" || source.length > bytes || new TextEncoder().encode(source).length > bytes)
    throw Error("Network input exceeds 8 MiB");
  await (ready ??= init());
  if (mode==="cpu") return host(source);
  // Validate all splits and compute bounds before requesting any device resources.
  let trainer = new Trainer(source);
  let connection;
  try {
    try {
      connection = await openDevice();
    } catch (error) {
      if (mode!=="auto") throw error;
      trainer.free();
      trainer = undefined;
      return host(source,readable(error));
    }
    const {device,name} = connection;
    const module = device.createShaderModule({code:trainer.shader()});
    const pipeline = await device.createComputePipelineAsync({layout:"auto",compute:{module,entryPoint:"main"}});
    while (trainer.count()) await dispatch(device,pipeline,trainer,trainer.count());
    const complete = trainer;
    trainer = undefined;
    return JSON.parse(complete.finish(name));
  } finally {
    trainer?.free();
    connection?.device.destroy();
  }
}
