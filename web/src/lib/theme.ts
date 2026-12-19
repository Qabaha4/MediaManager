export type Appearance = {
	preset: string;
	accent: string;
	radius: number;
};

export type ThemePreset = {
	id: string;
	swatch: string;
};

export const DEFAULT_APPEARANCE: Appearance = {
	preset: 'screening-room',
	accent: '',
	radius: 0.75
};

export const THEME_PRESETS: ThemePreset[] = [
	{
		id: 'screening-room',
		swatch: 'linear-gradient(135deg, #f5efe4 0%, #b36a20 50%, #1b1d22 100%)'
	},
	{ id: 'midnight', swatch: 'linear-gradient(135deg, #dbe8f5 0%, #2b78b8 50%, #131a26 100%)' },
	{ id: 'emerald', swatch: 'linear-gradient(135deg, #e1f2e6 0%, #2f9168 50%, #101d18 100%)' },
	{ id: 'rosewood', swatch: 'linear-gradient(135deg, #f6e4e1 0%, #b84c57 50%, #211416 100%)' },
	{ id: 'violet', swatch: 'linear-gradient(135deg, #eee4f7 0%, #7b52b8 50%, #191326 100%)' },
	{ id: 'slate', swatch: 'linear-gradient(135deg, #e7e9ee 0%, #647386 50%, #171a20 100%)' }
];

export const PRESET_IDS = new Set(THEME_PRESETS.map((preset) => preset.id));

const STORAGE_KEY = 'mm-appearance';
const HEX_COLOR = /^#[0-9a-fA-F]{6}$/;
const CUSTOM_ACCENT_PROPERTIES = [
	'--brand',
	'--brand-foreground',
	'--primary',
	'--primary-foreground',
	'--sidebar-primary',
	'--sidebar-primary-foreground',
	'--ring',
	'--sidebar-ring',
	'--glow'
];

let appliedAppearance: Appearance = { ...DEFAULT_APPEARANCE };

export function normalizeAppearance(input: Partial<Appearance> | null | undefined): Appearance {
	const preset =
		typeof input?.preset === 'string' && PRESET_IDS.has(input.preset)
			? input.preset
			: DEFAULT_APPEARANCE.preset;
	let accent = typeof input?.accent === 'string' ? input.accent.trim().toLowerCase() : '';
	if (accent && !HEX_COLOR.test(accent)) accent = '';
	const rawRadius = typeof input?.radius === 'number' ? input.radius : DEFAULT_APPEARANCE.radius;
	const radius = Number.isFinite(rawRadius)
		? Math.min(1.5, Math.max(0, Math.round(rawRadius * 100) / 100))
		: DEFAULT_APPEARANCE.radius;
	return { preset, accent, radius };
}

function hexLuminance(hex: string): number {
	const normalized = hex.replace('#', '');
	const channels = [0, 2, 4].map((index) => {
		const value = parseInt(normalized.slice(index, index + 2), 16) / 255;
		return value <= 0.03928 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4;
	});
	return 0.2126 * (channels[0] ?? 0) + 0.7152 * (channels[1] ?? 0) + 0.0722 * (channels[2] ?? 0);
}

export function readCachedAppearance(): Appearance | null {
	if (typeof window === 'undefined') return null;
	try {
		const raw = window.localStorage.getItem(STORAGE_KEY);
		if (!raw) return null;
		return normalizeAppearance(JSON.parse(raw) as Partial<Appearance>);
	} catch {
		return null;
	}
}

export function applyAppearance(
	input: Partial<Appearance> | null | undefined,
	options: { cache?: boolean } = {}
): Appearance {
	const appearance = normalizeAppearance(input);
	appliedAppearance = appearance;
	if (typeof document === 'undefined') return appearance;

	const root = document.documentElement;
	root.dataset.theme = appearance.preset;
	root.style.setProperty('--radius', `${appearance.radius}rem`);

	if (appearance.accent) {
		const foreground = hexLuminance(appearance.accent) > 0.48 ? '#0b0b0c' : '#ffffff';
		root.style.setProperty('--brand', appearance.accent);
		root.style.setProperty('--brand-foreground', foreground);
		root.style.setProperty('--primary', appearance.accent);
		root.style.setProperty('--primary-foreground', foreground);
		root.style.setProperty('--sidebar-primary', appearance.accent);
		root.style.setProperty('--sidebar-primary-foreground', foreground);
		root.style.setProperty('--ring', `color-mix(in oklch, ${appearance.accent} 55%, transparent)`);
		root.style.setProperty(
			'--sidebar-ring',
			`color-mix(in oklch, ${appearance.accent} 55%, transparent)`
		);
		root.style.setProperty('--glow', `color-mix(in oklch, ${appearance.accent} 12%, transparent)`);
	} else {
		for (const property of CUSTOM_ACCENT_PROPERTIES) root.style.removeProperty(property);
	}

	if (options.cache !== false && typeof window !== 'undefined') {
		try {
			window.localStorage.setItem(STORAGE_KEY, JSON.stringify(appearance));
		} catch {
			// Storage can be unavailable in private browsing; theme still applies.
		}
	}
	return appearance;
}

export function getAppliedAppearance(): Appearance {
	return { ...appliedAppearance };
}

export function hydrateCachedAppearance(): void {
	const cached = readCachedAppearance();
	if (cached) applyAppearance(cached, { cache: false });
}

export async function loadAppearanceFromServer(): Promise<Appearance | null> {
	if (typeof fetch === 'undefined') return null;
	try {
		const response = await fetch('/api/v1/theme', {
			headers: { Accept: 'application/json' },
			cache: 'no-store'
		});
		if (!response.ok) return null;
		const data = (await response.json()) as Partial<Appearance>;
		return applyAppearance(data);
	} catch {
		return null;
	}
}
