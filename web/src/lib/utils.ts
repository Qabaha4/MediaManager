import { type ClassValue, clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';
import { goto } from '$app/navigation';
import { resolve } from '$app/paths';
import { toast } from 'svelte-sonner';
import client from '$lib/api';
import type {
	Show,
	Movie,
	MediaTranslation,
	EpisodeTranslation,
	SeasonTranslation
} from '$lib/api/api';
import { getLocale, t, type Locale } from '$lib/i18n.svelte';

export const qualityMap: { [key: number]: string } = {
	1: '4K/UHD',
	2: '1080p/FullHD',
	3: '720p/HD',
	4: '480p/SD',
	5: 'unknown'
};
export const torrentStatusMap: { [key: number]: string } = {
	1: 'finished',
	2: 'downloading',
	3: 'error',
	4: 'unknown'
};

export function cn(...inputs: ClassValue[]) {
	return twMerge(clsx(inputs));
}

export function getTorrentQualityString(value: number): string {
	return qualityMap[value] || 'unknown';
}

export function getTorrentStatusString(value: number): string {
	return torrentStatusMap[value] || 'unknown';
}

export function getTorrentStatusLabel(value: number): string {
	return t(`torrentStatus.${getTorrentStatusString(value)}`);
}

export function getTorrentQualityLabel(value: number): string {
	const quality = getTorrentQualityString(value);
	return quality === 'unknown' ? t('quality.unknown') : quality;
}

export type LocalizableMedia = {
	id?: string;
	name: string;
	overview?: string | null;
	year: number | null;
	metadata_provider?: string;
	metadata_language?: string | null;
	metadata_translations?: Record<string, MediaTranslation> | null;
};

export function getMediaTranslation(
	media: LocalizableMedia,
	locale: Locale = getLocale()
): MediaTranslation | null {
	const translations = media.metadata_translations ?? {};
	return translations[locale] ?? translations.en ?? null;
}

export function getLocalizedMediaName(
	media: LocalizableMedia,
	locale: Locale = getLocale()
): string {
	const localized = getMediaTranslation(media, locale)?.name?.trim();
	return localized || media.name;
}

export function getLocalizedMediaOverview(
	media: LocalizableMedia,
	locale: Locale = getLocale()
): string {
	const localized = getMediaTranslation(media, locale)?.overview?.trim();
	if (localized) return localized;
	return media.overview ?? '';
}

export function getLocalizedMediaYear(
	media: LocalizableMedia,
	locale: Locale = getLocale()
): number | null {
	const translation = getMediaTranslation(media, locale);
	return translation?.year ?? media.year;
}

export type LocalizableSeason = {
	name: string;
	overview?: string | null;
	metadata_translations?: Record<string, SeasonTranslation> | null;
};

export type LocalizableEpisode = {
	title: string;
	overview?: string | null;
	metadata_translations?: Record<string, EpisodeTranslation> | null;
};

export type LocalizableShowMetadata = LocalizableMedia & {
	seasons?: Array<
		LocalizableSeason & {
			episodes?: LocalizableEpisode[];
		}
	>;
};

export function getLocalizedSeasonName(
	season: LocalizableSeason,
	locale: Locale = getLocale()
): string {
	const localized = season.metadata_translations?.[locale]?.name?.trim();
	return localized || season.name;
}

export function getLocalizedSeasonOverview(
	season: LocalizableSeason,
	locale: Locale = getLocale()
): string {
	const localized = season.metadata_translations?.[locale]?.overview?.trim();
	if (localized) return localized;
	return season.overview ?? '';
}

export function getLocalizedEpisodeTitle(
	episode: LocalizableEpisode,
	locale: Locale = getLocale()
): string {
	const localized = episode.metadata_translations?.[locale]?.title?.trim();
	return localized || episode.title;
}

export function getLocalizedEpisodeOverview(
	episode: LocalizableEpisode,
	locale: Locale = getLocale()
): string {
	const localized = episode.metadata_translations?.[locale]?.overview?.trim();
	if (localized) return localized;
	return episode.overview ?? '';
}

export function hasLocalizedSeasonMetadata(
	season: LocalizableSeason & { episodes?: LocalizableEpisode[] },
	locale: Locale = getLocale()
): boolean {
	if (locale === 'en') return true;
	if (!season.metadata_translations?.[locale]) return false;
	return (season.episodes ?? []).every((episode) =>
		Boolean(episode.metadata_translations?.[locale])
	);
}

export function hasLocalizedShowMetadata(
	show: LocalizableShowMetadata,
	locale: Locale = getLocale()
): boolean {
	if (!hasLocalizedMedia(show, locale)) return false;
	return (show.seasons ?? []).every((season) => hasLocalizedSeasonMetadata(season, locale));
}

export function hasLocalizedMedia(media: LocalizableMedia, locale: Locale = getLocale()): boolean {
	const translations = media.metadata_translations ?? {};
	if (Object.keys(translations).length === 0) {
		// Legacy rows store only their English base metadata and poster.
		return locale === 'en';
	}
	const translation = translations[locale];
	return Boolean(translation && translation.name && translation.has_poster);
}

export function getLocalizedPosterStem(
	media: { id?: string; metadata_translations?: Record<string, MediaTranslation> | null },
	locale: Locale = getLocale()
): string | null {
	if (!media.id) return null;
	const translations = media.metadata_translations ?? {};
	for (const candidate of [locale, 'en']) {
		if (translations[candidate]?.has_poster) {
			return `${media.id}.${candidate}`;
		}
	}
	// Backwards compatibility for rows created before localized posters existed.
	return media.id;
}

export function getFullyQualifiedMediaName(media: LocalizableMedia): string {
	let name = getLocalizedMediaName(media);
	const year = getLocalizedMediaYear(media);
	if (year != null) {
		name += ' (' + year + ')';
	}
	return name;
}

export function convertTorrentSeasonRangeToIntegerRange(seasons: number[]): string {
	if (seasons.length === 1) return seasons[0]?.toString() || 'unknown';
	else if (seasons.length > 1) {
		const lastSeason = seasons.at(-1);
		return seasons[0]?.toString() + '-' + (lastSeason?.toString() || 'unknown');
	} else {
		console.log('Error parsing season range: ' + seasons);
		return 'Error parsing season range: ' + seasons;
	}
}

export function convertTorrentEpisodeRangeToIntegerRange(episodes: number[]): string {
	if (episodes.length === 1) return episodes[0]?.toString() || 'unknown';
	else if (episodes.length > 1) {
		const lastEpisode = episodes.at(-1);
		return episodes[0]?.toString() + '-' + (lastEpisode?.toString() || 'unknown');
	} else {
		console.log('Error parsing episode range: ' + episodes);
		return 'Error parsing episode range: ' + episodes;
	}
}

export async function handleLogout() {
	await client.POST('/api/v1/auth/cookie/logout');
	await goto(resolve('/login', {}));
}

export async function handleOauth() {
	const { error, data } = await client.GET(`/api/v1/auth/oauth/authorize`, {
		params: {
			query: {
				scopes: ['openid', 'email', 'profile']
			}
		}
	});
	if (!error && data?.authorization_url) {
		window.location.href = data.authorization_url;
	} else {
		toast.error(t('auth.oauthFailed'));
	}
}

export function formatSecondsToOptimalUnit(seconds: number): string {
	if (seconds < 0) return '0s';

	const units = [
		{ name: 'y', seconds: 365.25 * 24 * 60 * 60 }, // year (accounting for leap years)
		{ name: 'mo', seconds: 30.44 * 24 * 60 * 60 }, // month (average)
		{ name: 'd', seconds: 24 * 60 * 60 }, // day
		{ name: 'h', seconds: 60 * 60 }, // hour
		{ name: 'm', seconds: 60 }, // minute
		{ name: 's', seconds: 1 } // second
	];

	for (const unit of units) {
		const value = seconds / unit.seconds;
		if (value >= 1) {
			return `${Math.floor(value)}${unit.name}`;
		}
	}

	return '0s';
}

export function handleQueryNotificationToast(count: number = 0, query: string = '') {
	if (count === 1 && query.length > 0) {
		toast.success(t('search.foundOne', { query }));
	} else if (count > 1 && query.length > 0) {
		toast.success(t('search.foundMany', { count, query }));
	} else if (count == 0) {
		toast.info(t('search.noResults', { query }));
	}
}

export function saveDirectoryPreview(media: Show | Movie, filePathSuffix: string = '') {
	// File paths always use the English base name so they do not change with the UI language.
	let baseName = media.name;
	if (media.year != null) {
		baseName += ' (' + media.year + ')';
	}
	let path = '/' + baseName + ' [' + media.metadata_provider + 'id-' + media.external_id + ']/';
	if ('seasons' in media) {
		path += ' Season XX/SXXEXX' + (filePathSuffix === '' ? '' : ' - ' + filePathSuffix) + '.mkv';
	} else {
		path += media.name + (filePathSuffix === '' ? '' : ' - ' + filePathSuffix) + '.mkv';
	}
	return path;
}

export function semverIsGreater(a: string, b: string) {
	return a.localeCompare(b, undefined, { numeric: true }) === 1;
}
export function isSemver(str: string) {
	return str.match(
		/^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$/
	);
}
