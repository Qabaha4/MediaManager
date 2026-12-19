<script lang="ts">
	import { onDestroy, onMount } from 'svelte';
	import { toast } from 'svelte-sonner';
	import { Check, LoaderCircle, Palette, RotateCcw, Save } from 'lucide-svelte';
	import client from '$lib/api';
	import * as Card from '$lib/components/ui/card/index.js';
	import { Button } from '$lib/components/ui/button/index.js';
	import { Input } from '$lib/components/ui/input/index.js';
	import { Label } from '$lib/components/ui/label/index.js';
	import { t } from '$lib/i18n.svelte';
	import {
		DEFAULT_APPEARANCE,
		THEME_PRESETS,
		applyAppearance,
		getAppliedAppearance,
		normalizeAppearance,
		type Appearance
	} from '$lib/theme';

	const PRESET_NAME_KEYS: Record<string, string> = {
		'screening-room': 'appearance.presetScreeningRoom',
		midnight: 'appearance.presetMidnight',
		emerald: 'appearance.presetEmerald',
		rosewood: 'appearance.presetRosewood',
		violet: 'appearance.presetViolet',
		slate: 'appearance.presetSlate'
	};
	const PRESET_DESC_KEYS: Record<string, string> = {
		'screening-room': 'appearance.presetScreeningRoomDesc',
		midnight: 'appearance.presetMidnightDesc',
		emerald: 'appearance.presetEmeraldDesc',
		rosewood: 'appearance.presetRosewoodDesc',
		violet: 'appearance.presetVioletDesc',
		slate: 'appearance.presetSlateDesc'
	};

	const initial = getAppliedAppearance();
	let saved = $state<Appearance>({ ...initial });
	let preset = $state(initial.preset);
	let accent = $state(initial.accent);
	let radius = $state(initial.radius);
	let loading = $state(true);
	let saving = $state(false);

	let dirty = $derived(
		preset !== saved.preset ||
			normalizeAppearance({ accent }).accent !== saved.accent ||
			Math.abs(radius - saved.radius) > 0.001
	);

	function applyDraft() {
		applyAppearance({ preset, accent, radius });
	}

	function selectPreset(id: string) {
		preset = id;
		applyDraft();
	}

	function handleColorInput(event: Event) {
		accent = (event.currentTarget as HTMLInputElement).value.toLowerCase();
		applyDraft();
	}

	function commitAccent() {
		accent = normalizeAppearance({ accent }).accent;
		applyDraft();
	}

	function clearAccent() {
		accent = '';
		applyDraft();
	}

	function handleRadiusInput(event: Event) {
		radius = Number((event.currentTarget as HTMLInputElement).value);
		applyDraft();
	}

	function discard() {
		preset = saved.preset;
		accent = saved.accent;
		radius = saved.radius;
		applyDraft();
	}

	function resetDefaults() {
		preset = DEFAULT_APPEARANCE.preset;
		accent = DEFAULT_APPEARANCE.accent;
		radius = DEFAULT_APPEARANCE.radius;
		applyDraft();
		toast.info(t('appearance.defaultsRestored'));
	}

	async function save() {
		saving = true;
		const normalized = normalizeAppearance({ preset, accent, radius });
		try {
			const response = await fetch('/api/v1/admin/config/appearance', {
				method: 'PUT',
				credentials: 'include',
				headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
				body: JSON.stringify(normalized)
			});
			if (!response.ok) throw new Error(`HTTP ${response.status}`);
			const payload = (await response.json().catch(() => null)) as {
				appearance?: Partial<Appearance>;
			} | null;
			const persisted = normalizeAppearance(payload?.appearance ?? normalized);
			saved = { ...persisted };
			preset = persisted.preset;
			accent = persisted.accent;
			radius = persisted.radius;
			applyAppearance(persisted);
			toast.success(t('appearance.saved'));
		} catch {
			toast.error(t('appearance.saveFailed'));
		}
		saving = false;
	}

	async function load() {
		loading = true;
		const { data, error } = await client.GET('/api/v1/admin/config/integrations');
		if (error || !data) {
			toast.error(t('appearance.loadFailed'));
			loading = false;
			return;
		}
		const stored = (data as { appearance?: Partial<Appearance> }).appearance;
		const persisted = normalizeAppearance(stored ?? saved);
		saved = { ...persisted };
		preset = persisted.preset;
		accent = persisted.accent;
		radius = persisted.radius;
		applyAppearance(persisted);
		loading = false;
	}

	onMount(load);
	onDestroy(() => {
		// Drop any unsaved preview when leaving the settings tab.
		applyAppearance(saved);
	});
</script>

<Card.Root id="appearance">
	<Card.Header>
		<Card.Title>{t('appearance.title')}</Card.Title>
		<Card.Description>{t('appearance.desc')}</Card.Description>
	</Card.Header>
	<Card.Content class="space-y-6">
		<section class="space-y-3">
			<div>
				<h3 class="text-sm font-semibold">{t('appearance.preset')}</h3>
				<p class="text-xs text-muted-foreground">{t('appearance.presetDesc')}</p>
			</div>
			<div class="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
				{#each THEME_PRESETS as theme (theme.id)}
					{@const active = preset === theme.id}
					<button
						type="button"
						aria-pressed={active}
						disabled={loading}
						onclick={() => selectPreset(theme.id)}
						class="group relative flex items-center gap-3 rounded-2xl border p-3 text-start transition-[background-color,border-color,box-shadow,transform] duration-300 ease-[cubic-bezier(0.22,1,0.36,1)] focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background focus-visible:outline-none active:scale-[0.99] disabled:pointer-events-none disabled:opacity-50 {active
							? 'border-primary bg-primary/10 shadow-[0_10px_24px_-16px_var(--brand)]'
							: 'border-border bg-card/60 hover:border-brand/35 hover:bg-brand/5'}"
					>
						<span
							aria-hidden="true"
							class="size-10 shrink-0 rounded-xl border border-black/10 shadow-[inset_0_1px_0_oklch(1_0_0/0.35),0_4px_10px_-6px_oklch(0_0_0/0.5)]"
							style={`background: ${theme.swatch}`}
						></span>
						<span class="min-w-0 flex-1">
							<span class="block text-sm font-semibold"
								>{t(PRESET_NAME_KEYS[theme.id] ?? theme.id)}</span
							>
							<span class="mt-0.5 block text-xs leading-snug text-muted-foreground">
								{t(PRESET_DESC_KEYS[theme.id] ?? theme.id)}
							</span>
						</span>
						{#if active}
							<span
								class="flex size-5 shrink-0 items-center justify-center rounded-full bg-primary text-primary-foreground"
							>
								<Check class="size-3" />
							</span>
						{/if}
					</button>
				{/each}
			</div>
		</section>

		<div class="grid gap-4 lg:grid-cols-2">
			<section class="space-y-3 rounded-2xl border border-border/70 bg-card/50 p-4">
				<div class="flex flex-wrap items-start justify-between gap-2">
					<div>
						<h3 class="text-sm font-semibold">{t('appearance.accent')}</h3>
						<p class="text-xs text-muted-foreground">{t('appearance.accentDesc')}</p>
					</div>
					{#if accent}
						<Button variant="ghost" size="sm" onclick={clearAccent} disabled={loading || saving}>
							{t('appearance.usePresetAccent')}
						</Button>
					{/if}
				</div>
				<div class="flex flex-wrap items-center gap-3">
					<label
						class="relative block size-11 shrink-0 cursor-pointer overflow-hidden rounded-xl border border-border shadow-sm focus-within:ring-2 focus-within:ring-ring focus-within:ring-offset-2 focus-within:ring-offset-background"
						title={t('appearance.customColor')}
					>
						<input
							type="color"
							class="absolute inset-0 size-full cursor-pointer opacity-0"
							aria-label={t('appearance.customColor')}
							value={accent || '#c07a2c'}
							oninput={handleColorInput}
							disabled={loading || saving}
						/>
						<span
							aria-hidden="true"
							class="pointer-events-none absolute inset-0"
							style={`background: ${accent || 'var(--brand)'}`}
						></span>
					</label>
					<div class="min-w-0 flex-1 space-y-1.5 sm:max-w-48">
						<Label class="sr-only" for="appearance-accent">{t('appearance.hexValue')}</Label>
						<Input
							id="appearance-accent"
							class="font-mono"
							placeholder="#c07a2c"
							bind:value={accent}
							onchange={commitAccent}
							disabled={loading || saving}
						/>
					</div>
					<span class="text-xs text-muted-foreground">
						{accent ? accent : t('appearance.noAccent')}
					</span>
				</div>
			</section>

			<section class="space-y-3 rounded-2xl border border-border/70 bg-card/50 p-4">
				<div class="flex items-center justify-between gap-2">
					<div>
						<h3 class="text-sm font-semibold">{t('appearance.radius')}</h3>
						<p class="text-xs text-muted-foreground">{t('appearance.radiusDesc')}</p>
					</div>
					<span class="rounded-lg border border-border/70 bg-muted/60 px-2 py-1 font-mono text-xs">
						{radius.toFixed(2)} rem
					</span>
				</div>
				<div class="space-y-1">
					<input
						type="range"
						min="0"
						max="1.5"
						step="0.05"
						value={radius}
						oninput={handleRadiusInput}
						disabled={loading || saving}
						class="h-5 w-full cursor-pointer accent-[var(--brand)] disabled:cursor-not-allowed disabled:opacity-50"
						aria-label={t('appearance.radius')}
					/>
					<div class="flex justify-between font-mono text-[0.68rem] text-muted-foreground">
						<span>0.00</span>
						<span>0.75</span>
						<span>1.50</span>
					</div>
				</div>
			</section>
		</div>

		<section class="space-y-2 rounded-2xl border border-dashed border-border/80 bg-muted/25 p-4">
			<div>
				<h3 class="text-sm font-semibold">{t('appearance.preview')}</h3>
				<p class="text-xs text-muted-foreground">{t('appearance.previewDesc')}</p>
			</div>
			<div class="flex flex-wrap items-center gap-2">
				<span
					class="rounded-lg px-3 py-1.5 text-xs font-semibold"
					style="background: var(--brand); color: var(--brand-foreground)"
				>
					{t('common.save')}
				</span>
				<span
					class="rounded-lg border border-border bg-card px-3 py-1.5 text-xs font-medium text-card-foreground"
				>
					{t('common.details')}
				</span>
				<span
					class="rounded-lg border border-border bg-background px-3 py-1.5 text-xs font-medium text-foreground"
				>
					{t('settings.title')}
				</span>
				<span
					class="rounded-lg border border-border bg-secondary px-3 py-1.5 text-xs font-medium text-secondary-foreground"
				>
					{t('common.default')}
				</span>
				<span class="rounded-lg bg-primary/15 px-3 py-1.5 text-xs font-semibold text-primary">
					{t('common.search')}
				</span>
			</div>
		</section>

		<div class="flex flex-wrap items-center gap-2">
			<Button onclick={save} disabled={loading || saving || !dirty}>
				{#if saving}<LoaderCircle class="animate-spin" />{:else}<Save />{/if}
				{t('appearance.save')}
			</Button>
			<Button variant="outline" onclick={discard} disabled={loading || saving || !dirty}>
				<RotateCcw />
				{t('appearance.reset')}
			</Button>
			<Button variant="ghost" onclick={resetDefaults} disabled={loading || saving}>
				<Palette />
				{t('appearance.resetDefaults')}
			</Button>
			<span class="ms-auto text-xs font-medium {dirty ? 'text-warning' : 'text-muted-foreground'}">
				{dirty ? t('appearance.unsavedBadge') : t('appearance.savedBadge')}
			</span>
		</div>
	</Card.Content>
</Card.Root>
