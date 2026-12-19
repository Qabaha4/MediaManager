<script lang="ts">
	import { onMount } from 'svelte';
	import { toast } from 'svelte-sonner';
	import { LoaderCircle, Plus, Trash2 } from 'lucide-svelte';
	import client from '$lib/api';
	import * as Card from '$lib/components/ui/card/index.js';
	import { Button } from '$lib/components/ui/button/index.js';
	import { Input } from '$lib/components/ui/input/index.js';
	import { Label } from '$lib/components/ui/label/index.js';
	import { Switch } from '$lib/components/ui/switch/index.js';
	import { t } from '$lib/i18n.svelte';

	// Editable rows keep comma-separated text; converted to lists on save.
	let titleRules = $state<{ name: string; keywords: string; score: number; negate: boolean }[]>([]);
	let flagRules = $state<{ name: string; flags: string; score: number; negate: boolean }[]>([]);
	let ruleSets = $state<{ name: string; libraries: string; ruleNames: string }[]>([]);
	let loading = $state(true);
	let saving = $state(false);

	const splitList = (value: string) =>
		value
			.split(/[,\n]/)
			.map((s) => s.trim())
			.filter(Boolean);

	async function load() {
		const { data, error } = await client.GET('/api/v1/admin/config/integrations');
		if (error || !data) {
			toast.error(t('scoring.loadFailed'));
			loading = false;
			return;
		}
		titleRules = data.scoring_rules.title_scoring_rules.map((r) => ({
			name: r.name,
			keywords: r.keywords.join(', '),
			score: r.score_modifier,
			negate: r.negate
		}));
		flagRules = data.scoring_rules.indexer_flag_scoring_rules.map((r) => ({
			name: r.name,
			flags: r.flags.join(', '),
			score: r.score_modifier,
			negate: r.negate
		}));
		ruleSets = data.scoring_rules.scoring_rule_sets.map((s) => ({
			name: s.name,
			libraries: s.libraries.join(', '),
			ruleNames: s.rule_names.join(', ')
		}));
		loading = false;
	}

	async function save() {
		saving = true;
		const { error } = await client.PUT('/api/v1/admin/config/scoring-rules', {
			body: {
				title_scoring_rules: titleRules
					.filter((r) => r.name.trim())
					.map((r) => ({
						name: r.name.trim(),
						keywords: splitList(r.keywords),
						score_modifier: Number(r.score),
						negate: r.negate
					})),
				indexer_flag_scoring_rules: flagRules
					.filter((r) => r.name.trim())
					.map((r) => ({
						name: r.name.trim(),
						flags: splitList(r.flags),
						score_modifier: Number(r.score),
						negate: r.negate
					})),
				scoring_rule_sets: ruleSets
					.filter((r) => r.name.trim())
					.map((r) => ({
						name: r.name.trim(),
						libraries: splitList(r.libraries),
						rule_names: splitList(r.ruleNames)
					}))
			}
		});
		saving = false;
		if (error) return toast.error(t('scoring.saveFailed'));
		toast.success(t('scoring.saved'));
	}

	onMount(load);
</script>

<Card.Root id="scoring-rules">
	<Card.Header>
		<Card.Title>{t('scoring.title')}</Card.Title>
		<Card.Description>
			{t('scoring.desc')}
		</Card.Description>
	</Card.Header>
	<Card.Content class="space-y-8">
		<section class="space-y-3">
			<h3 class="font-semibold">{t('scoring.titleRules')}</h3>
			{#each titleRules as rule, i (i)}
				<div
					class="grid items-end gap-3 rounded-xl border p-3 sm:grid-cols-[1fr_2fr_7rem_auto_auto]"
				>
					<div class="space-y-1.5">
						<Label for={`title-name-${i}`}>{t('admin.name')}</Label>
						<Input
							bind:value={rule.name}
							id={`title-name-${i}`}
							placeholder="prefer_h265"
							disabled={loading}
						/>
					</div>
					<div class="space-y-1.5">
						<Label for={`title-kw-${i}`}>{t('scoring.keywords')}</Label>
						<Input
							bind:value={rule.keywords}
							id={`title-kw-${i}`}
							placeholder="h265, hevc, x265"
							disabled={loading}
						/>
					</div>
					<div class="space-y-1.5">
						<Label for={`title-score-${i}`}>{t('scoring.score')}</Label>
						<Input
							bind:value={rule.score}
							id={`title-score-${i}`}
							type="number"
							disabled={loading}
						/>
					</div>
					<div class="space-y-1.5">
						<Label for={`title-neg-${i}`}>{t('scoring.negate')}</Label>
						<Switch bind:checked={rule.negate} id={`title-neg-${i}`} disabled={loading} />
					</div>
					<Button
						variant="ghost"
						size="icon"
						aria-label={t('scoring.deleteTitleRule')}
						onclick={() => (titleRules = titleRules.filter((_, j) => j !== i))}
					>
						<Trash2 />
					</Button>
				</div>
			{:else}
				<p class="text-sm text-muted-foreground">{t('scoring.noTitleRules')}</p>
			{/each}
			<Button
				variant="outline"
				disabled={loading}
				onclick={() =>
					(titleRules = [...titleRules, { name: '', keywords: '', score: 0, negate: false }])}
			>
				<Plus />
				{t('scoring.addTitleRule')}
			</Button>
		</section>

		<section class="space-y-3">
			<h3 class="font-semibold">{t('scoring.flagRules')}</h3>
			{#each flagRules as rule, i (i)}
				<div
					class="grid items-end gap-3 rounded-xl border p-3 sm:grid-cols-[1fr_2fr_7rem_auto_auto]"
				>
					<div class="space-y-1.5">
						<Label for={`flag-name-${i}`}>{t('admin.name')}</Label>
						<Input
							bind:value={rule.name}
							id={`flag-name-${i}`}
							placeholder="prefer_freeleech"
							disabled={loading}
						/>
					</div>
					<div class="space-y-1.5">
						<Label for={`flag-list-${i}`}>{t('scoring.flags')}</Label>
						<Input
							bind:value={rule.flags}
							id={`flag-list-${i}`}
							placeholder="freeleech, freeleech75"
							disabled={loading}
						/>
					</div>
					<div class="space-y-1.5">
						<Label for={`flag-score-${i}`}>{t('scoring.score')}</Label>
						<Input
							bind:value={rule.score}
							id={`flag-score-${i}`}
							type="number"
							disabled={loading}
						/>
					</div>
					<div class="space-y-1.5">
						<Label for={`flag-neg-${i}`}>{t('scoring.negate')}</Label>
						<Switch bind:checked={rule.negate} id={`flag-neg-${i}`} disabled={loading} />
					</div>
					<Button
						variant="ghost"
						size="icon"
						aria-label={t('scoring.deleteFlagRule')}
						onclick={() => (flagRules = flagRules.filter((_, j) => j !== i))}
					>
						<Trash2 />
					</Button>
				</div>
			{:else}
				<p class="text-sm text-muted-foreground">{t('scoring.noFlagRules')}</p>
			{/each}
			<Button
				variant="outline"
				disabled={loading}
				onclick={() =>
					(flagRules = [...flagRules, { name: '', flags: '', score: 0, negate: false }])}
			>
				<Plus />
				{t('scoring.addFlagRule')}
			</Button>
		</section>

		<section class="space-y-3">
			<h3 class="font-semibold">{t('scoring.ruleSets')}</h3>
			{#each ruleSets as set, i (i)}
				<div class="grid items-end gap-3 rounded-xl border p-3 lg:grid-cols-[1fr_1fr_2fr_auto]">
					<div class="space-y-1.5">
						<Label for={`set-name-${i}`}>{t('admin.name')}</Label>
						<Input
							bind:value={set.name}
							id={`set-name-${i}`}
							placeholder="default"
							disabled={loading}
						/>
					</div>
					<div class="space-y-1.5">
						<Label for={`set-libs-${i}`}>{t('scoring.libraries')}</Label>
						<Input
							bind:value={set.libraries}
							id={`set-libs-${i}`}
							placeholder="ALL_TV, ALL_MOVIES"
							disabled={loading}
						/>
					</div>
					<div class="space-y-1.5">
						<Label for={`set-rules-${i}`}>{t('scoring.ruleNames')}</Label>
						<Input
							bind:value={set.ruleNames}
							id={`set-rules-${i}`}
							placeholder="prefer_h265, avoid_cam"
							disabled={loading}
						/>
					</div>
					<Button
						variant="ghost"
						size="icon"
						aria-label={t('scoring.deleteRuleSet')}
						onclick={() => (ruleSets = ruleSets.filter((_, j) => j !== i))}
					>
						<Trash2 />
					</Button>
				</div>
			{:else}
				<p class="text-sm text-muted-foreground">{t('scoring.noRuleSets')}</p>
			{/each}
			<Button
				variant="outline"
				disabled={loading}
				onclick={() => (ruleSets = [...ruleSets, { name: '', libraries: '', ruleNames: '' }])}
			>
				<Plus />
				{t('scoring.addRuleSet')}
			</Button>
		</section>

		<Button onclick={save} disabled={loading || saving}>
			{#if saving}<LoaderCircle class="animate-spin" />{/if}
			{t('scoring.save')}
		</Button>
	</Card.Content>
</Card.Root>
