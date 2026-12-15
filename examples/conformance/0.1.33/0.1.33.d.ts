/* tslint:disable */
/* eslint-disable */

/**
 * Evaluate JMax source code and return JSON result.
 *
 * Returns JSON object:
 * ```json
 * { "ok": true, "value": "42.0", "type": "f64", "energy_pj": 714, "plots": [] }
 * ```
 * or on error:
 * ```json
 * { "ok": false, "error": "parse error at 1:5: expected..." }
 * ```
 */
export function _eval(source: string): string;

/**
 * List all built-in functions (for autocomplete).
 */
export function builtins(): string;

/**
 * Parse a diagram draft or evaluate it with the shared Rust graph engine.
 */
export function diagram(json: string, run: boolean): string;

export function forget_workspace(id: number): void;

/**
 * Parse, format and reparse a JMax module. Edits use UTF-16 offsets for editors.
 */
export function format_module(source: string): string;

/**
 * Interleaved I,Q values and per-axis calibration. Values are in dB re 1 V.
 */
export function iq_spectrum(raw: Float64Array, dc_i: number, dc_q: number, volts_i: number, volts_q: number, skew_deg: number): Float64Array;

/**
 * Train a reproducible model or evaluate a named-feature batch.
 */
export function learn(json: string): string;

/**
 * Read a model project or model script, serialize it, or simulate the selected parameter set.
 */
export function model_project(source: string, action: string): string;

export function notebook_step(text: string, index: number, fresh: boolean, source_only: boolean): string;

/**
 * Parse JMax source and return AST as JSON (for syntax highlighting, etc.)
 */
export function parse(source: string): string;

/**
 * Reuse only the reserved profiling session. The caller supplies the
 * notebook execution prefix or independent script, exactly as in Studio.
 */
export function profile_workspace(source: string, reset: boolean): string;

/**
 * Run exact symbolic analysis locally. Only native verification may
 * upgrade a generated obligation to a kernel-checked result.
 */
export function reason(input: string): string;

export function session_workspace(id: number, source: string): string;

/**
 * Compare terrain profiles and backhaul scenarios locally.
 */
export function site_study(input: string): string;

export function touchstone_import(text: string, name: string): string;

/**
 * Capture the names, values and figures from a single strict interpreter pass.
 */
export function workspace(source: string): string;

export type InitInput = RequestInfo | URL | Response | BufferSource | WebAssembly.Module;

export interface InitOutput {
    readonly memory: WebAssembly.Memory;
    readonly _eval: (a: number, b: number) => [number, number];
    readonly builtins: () => [number, number];
    readonly diagram: (a: number, b: number, c: number) => [number, number, number, number];
    readonly format_module: (a: number, b: number) => [number, number, number, number];
    readonly iq_spectrum: (a: number, b: number, c: number, d: number, e: number, f: number, g: number) => [number, number, number, number];
    readonly learn: (a: number, b: number) => [number, number, number, number];
    readonly model_project: (a: number, b: number, c: number, d: number) => [number, number, number, number];
    readonly parse: (a: number, b: number) => [number, number];
    readonly reason: (a: number, b: number) => [number, number];
    readonly session_workspace: (a: number, b: number, c: number) => [number, number];
    readonly site_study: (a: number, b: number) => [number, number, number, number];
    readonly workspace: (a: number, b: number) => [number, number];
    readonly forget_workspace: (a: number) => void;
    readonly profile_workspace: (a: number, b: number, c: number) => [number, number, number, number];
    readonly notebook_step: (a: number, b: number, c: number, d: number, e: number) => [number, number];
    readonly touchstone_import: (a: number, b: number, c: number, d: number) => [number, number];
    readonly __wbindgen_externrefs: WebAssembly.Table;
    readonly __wbindgen_malloc: (a: number, b: number) => number;
    readonly __wbindgen_realloc: (a: number, b: number, c: number, d: number) => number;
    readonly __wbindgen_free: (a: number, b: number, c: number) => void;
    readonly __externref_table_dealloc: (a: number) => void;
    readonly __wbindgen_start: () => void;
}

export type SyncInitInput = BufferSource | WebAssembly.Module;

/**
 * Instantiates the given `module`, which can either be bytes or
 * a precompiled `WebAssembly.Module`.
 *
 * @param {{ module: SyncInitInput }} module - Passing `SyncInitInput` directly is deprecated.
 *
 * @returns {InitOutput}
 */
export function initSync(module: { module: SyncInitInput } | SyncInitInput): InitOutput;

/**
 * If `module_or_path` is {RequestInfo} or {URL}, makes a request and
 * for everything else, calls `WebAssembly.instantiate` directly.
 *
 * @param {{ module_or_path: InitInput | Promise<InitInput> }} module_or_path - Passing `InitInput` directly is deprecated.
 *
 * @returns {Promise<InitOutput>}
 */
export default function __wbg_init (module_or_path?: { module_or_path: InitInput | Promise<InitInput> } | InitInput | Promise<InitInput>): Promise<InitOutput>;
