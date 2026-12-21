import { untrack } from 'svelte';
import { env } from '$env/dynamic/public';
import { SvelteURLSearchParams } from 'svelte/reactivity';
import type { IndexerQueryResult } from '$lib/api/api';

export type TorrentSearchStatus = 'idle' | 'searching' | 'done' | 'error';

/** Delay before an automatic search fires while the user is still typing. */
export const SEARCH_DEBOUNCE_MS = 2500;

type StreamEvent =
	| { type: 'batch'; torrents: IndexerQueryResult[] }
	| { type: 'done'; count: number }
	| { type: 'error'; message?: string };

/**
 * Shared reactive state for torrent searches.
 *
 * `stream()` consumes the backend NDJSON search endpoints and appends each
 * batch as soon as it arrives, so initial results show up quickly while slower
 * indexers keep finishing in the background. The stream is considered complete
 * as soon as the explicit `done` event arrives, even if the connection lingers.
 */
export class TorrentSearch {
	results = $state<IndexerQueryResult[]>([]);
	status = $state<TorrentSearchStatus>('idle');
	error = $state<string | null>(null);
	searchToken = $state(0);

	private controller: AbortController | null = null;
	private activeRun = 0;

	cancel() {
		this.activeRun += 1;
		this.controller?.abort();
		this.controller = null;
		// Read state untracked so callers inside $effect don't subscribe to
		// search state changes (which would re-trigger the effect on every batch).
		if (untrack(() => this.status) === 'searching') {
			this.status = untrack(() => this.results.length) > 0 ? 'done' : 'idle';
		}
	}

	reset() {
		untrack(() => this.cancel());
		this.results = [];
		this.status = 'idle';
		this.error = null;
	}

	private begin() {
		this.cancel();
		const run = this.activeRun;
		this.results = [];
		this.error = null;
		this.status = 'searching';
		this.searchToken += 1;
		return run;
	}

	async stream(
		path: string,
		params: Record<string, string | number | undefined | null> = {},
		options: { signal?: AbortSignal } = {}
	): Promise<boolean> {
		const run = this.begin();
		const controller = new AbortController();
		this.controller = controller;

		const externalSignal = options.signal;
		const abortFromExternal = () => controller.abort();
		if (externalSignal) {
			if (externalSignal.aborted) {
				controller.abort();
			} else {
				externalSignal.addEventListener('abort', abortFromExternal, { once: true });
			}
		}

		const query = new SvelteURLSearchParams();
		for (const [key, value] of Object.entries(params)) {
			if (value !== undefined && value !== null && value !== '') {
				query.set(key, String(value));
			}
		}
		const queryString = query.toString();
		const base = (env.PUBLIC_API_URL ?? '').replace(/\/+$/, '');
		const url = `${base}${path}${queryString ? `?${queryString}` : ''}`;

		try {
			const response = await fetch(url, {
				credentials: 'include',
				signal: controller.signal,
				headers: { Accept: 'application/x-ndjson' }
			});
			if (!response.ok) {
				throw new Error(`${response.status} ${response.statusText}`.trim());
			}
			if (!response.body) {
				throw new Error('Streaming responses are not supported by this browser.');
			}

			const reader = response.body.getReader();
			const decoder = new TextDecoder();
			let buffer = '';
			let completed = false;

			const handleLine = (line: string): boolean => {
				const trimmed = line.trim();
				if (!trimmed) return false;
				const event = JSON.parse(trimmed) as StreamEvent;
				if (event.type === 'batch') {
					if (this.activeRun === run && event.torrents.length > 0) {
						this.results = [...this.results, ...event.torrents];
					}
				} else if (event.type === 'done') {
					return true;
				} else if (event.type === 'error') {
					throw new Error(event.message || 'Search failed');
				}
				return false;
			};

			while (!completed) {
				const { done, value } = await reader.read();
				if (done) break;
				buffer += decoder.decode(value, { stream: true });
				let newline = buffer.indexOf('\n');
				while (newline >= 0) {
					const line = buffer.slice(0, newline);
					buffer = buffer.slice(newline + 1);
					if (handleLine(line)) {
						completed = true;
						break;
					}
					newline = buffer.indexOf('\n');
				}
			}
			if (!completed) {
				buffer += decoder.decode();
				if (buffer.trim()) handleLine(buffer);
			} else {
				// The backend signalled completion; don't keep the UI spinning if
				// a proxy or browser keeps the underlying connection open.
				void reader.cancel().catch(() => {});
				controller.abort();
			}

			if (this.activeRun !== run) return false;
			this.status = 'done';
			return true;
		} catch (error: unknown) {
			if (this.activeRun !== run || controller.signal.aborted) return false;
			this.error = error instanceof Error ? error.message : String(error);
			this.status = 'error';
			controller.abort();
			return false;
		} finally {
			if (externalSignal) {
				externalSignal.removeEventListener('abort', abortFromExternal);
			}
			if (this.controller === controller) this.controller = null;
		}
	}

	/**
	 * Run a regular (non-streaming) search and publish its results once ready.
	 */
	async collect(fetcher: () => Promise<IndexerQueryResult[]>): Promise<boolean> {
		const run = this.begin();
		try {
			const results = await fetcher();
			if (this.activeRun !== run) return false;
			this.results = results;
			this.status = 'done';
			return true;
		} catch (error: unknown) {
			if (this.activeRun !== run) return false;
			this.error = error instanceof Error ? error.message : String(error);
			this.status = 'error';
			return false;
		}
	}
}
