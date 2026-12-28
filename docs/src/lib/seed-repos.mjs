/**
 * The two repositories the app seeds on first launch (AddonStore.kt), as the
 * build sees them. Shared by the prerendered /addons/<slug>/ pages and the
 * snapshot script; the client copy of the same list lives in
 * src/store/lib/storage.ts (SEEDED_REPOS) — keep the URLs identical.
 */
import { existsSync } from 'node:fs';
import { readFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';

/**
 * @typedef {{ slug: string, input: string, url: string }} Seed
 * @typedef {{ manifest: any, source: 'live' | 'snapshot' }} Loaded
 * @typedef {Record<string, Loaded & { seed: Seed }>} SeedMap
 */

/** @type {Seed[]} */
export const SEEDS = [
        {
                slug: 'official',
                input: 'https://github.com/wasi-master/wmkeyboard-addon-repository',
                url: 'https://raw.githubusercontent.com/wasi-master/wmkeyboard-addon-repository/HEAD/wmkeyboard-repo.json',
        },
        {
                slug: 'sounds',
                input: 'https://github.com/wasi-master/wmkeyboard-monkeytype-sounds',
                url: 'https://raw.githubusercontent.com/wasi-master/wmkeyboard-monkeytype-sounds/HEAD/wmkeyboard-repo.json',
        },
];

/** Live manifest text, or throws. */
/** @param {Seed} seed */
export async function fetchSeed(seed, { timeoutMs = 12_000 } = {}) {
        const ctl = new AbortController();
        const t = setTimeout(() => ctl.abort(), timeoutMs);
        try {
                const res = await fetch(seed.url, { signal: ctl.signal, headers: { 'User-Agent': 'wmkeyboard-docs-build' } });
                if (!res.ok) throw new Error(`${seed.url}: HTTP ${res.status}`);
                const text = await res.text();
                const json = JSON.parse(text);
                if (json.format !== 'wmkeyboard-repo') throw new Error(`${seed.url}: not a wmkeyboard-repo manifest`);
                return text;
        } finally {
                clearTimeout(t);
        }
}

/**
 * The snapshot file of a seed, found from the working directory rather than
 * from `import.meta.url`: at render time this module is a chunk inside
 * dist/.prerender/, so a URL built from its own file points into the bundle
 * and misses the data. `astro build` keeps its working directory at the
 * project root.
 */
function snapshotPath(slug) {
        let dir = process.cwd();
        for (let i = 0; i < 6; i += 1) {
                for (const root of [join(dir, 'src/data/addons'), join(dir, 'docs/src/data/addons')]) {
                        if (existsSync(root)) return join(root, `${slug}.json`);
                }
                const parent = dirname(dir);
                if (parent === dir) break;
                dir = parent;
        }
        return join(process.cwd(), `src/data/addons/${slug}.json`);
}

/**
 * Live manifest when reachable, the committed snapshot otherwise. Returns the
 * parsed JSON plus where it came from, so the page can say when it's stale.
 */
/** @param {Seed} seed @returns {Promise<Loaded>} */
export async function loadSeed(seed) {
        try {
                const text = await fetchSeed(seed);
                return { manifest: JSON.parse(text), source: 'live' };
        } catch (e) {
                const text = await readFile(snapshotPath(seed.slug), 'utf8');
                console.warn(`[addons] ${seed.slug}: live fetch failed (${e.message}); using snapshot`);
                return { manifest: JSON.parse(text), source: 'snapshot' };
        }
}

/** @returns {Promise<SeedMap>} */
export async function loadAllSeeds() {
        /** @type {SeedMap} */
        const out = {};
        for (const seed of SEEDS) out[seed.slug] = { seed, ...(await loadSeed(seed)) };
        return out;
}
