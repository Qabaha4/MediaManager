// Shared search/filter/sort logic for the Movies and TV library pages.

import type { MediaTranslation } from '$lib/api/api';
import {
	getLocalizedMediaName,
	getLocalizedMediaOverview,
	getLocalizedMediaYear
} from '$lib/utils';

export type MediaLike = {
	name: string;
	year?: number | null;
	library?: string;
	overview?: string | null;
	ended?: boolean;
	metadata_language?: string | null;
	metadata_translations?: Record<string, MediaTranslation> | null;
};

export type MediaSort = 'title' | 'year-desc' | 'year-asc';
export type MediaStatus = 'all' | 'ongoing' | 'ended';

export function applyMediaFilter<T extends MediaLike>(
	items: T[],
	opts: { query: string; sort: MediaSort; library: string; status?: MediaStatus }
): T[] {
	const q = opts.query.trim().toLowerCase();
	let result = items.filter((item) => {
		if (opts.library && item.library !== opts.library) return false;
		if (opts.status === 'ongoing' && item.ended) return false;
		if (opts.status === 'ended' && !item.ended) return false;
		if (!q) return true;
		const localizedName = getLocalizedMediaName({ ...item, year: item.year ?? null });
		const localizedOverview = getLocalizedMediaOverview({ ...item, year: item.year ?? null });
		const year = getLocalizedMediaYear({ ...item, year: item.year ?? null });
		const haystack = [
			item.name,
			item.year ?? '',
			item.overview ?? '',
			localizedName,
			localizedOverview,
			year ?? ''
		]
			.join(' ')
			.toLowerCase();
		return haystack.includes(q);
	});

	result = [...result].sort((a, b) => {
		const aName = getLocalizedMediaName({ ...a, year: a.year ?? null });
		const bName = getLocalizedMediaName({ ...b, year: b.year ?? null });
		switch (opts.sort) {
			case 'year-desc':
				return (b.year ?? 0) - (a.year ?? 0) || aName.localeCompare(bName);
			case 'year-asc':
				return (a.year ?? 9999) - (b.year ?? 9999) || aName.localeCompare(bName);
			default:
				return aName.localeCompare(bName);
		}
	});
	return result;
}

export function uniqueLibraries<T extends MediaLike>(items: T[]): string[] {
	return [...new Set(items.map((i) => i.library).filter((l): l is string => !!l))].sort();
}
