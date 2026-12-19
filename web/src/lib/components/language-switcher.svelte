<script lang="ts">
	import { Languages } from 'lucide-svelte';
	import { getLocale, setLocale, t } from '$lib/i18n.svelte';

	let { compact = false }: { compact?: boolean } = $props();
</script>

{#if compact}
	<div
		class="flex h-9 items-center gap-1 rounded-xl border border-border/60 bg-muted/60 p-1 shadow-[inset_0_1px_2px_oklch(0_0_0/0.06)]"
		role="group"
		aria-label={t('nav.language')}
	>
		<button
			type="button"
			onclick={() => setLocale('en')}
			aria-pressed={getLocale() === 'en'}
			title={t('nav.languageEnglish')}
			class="flex h-7 min-w-8 flex-1 items-center justify-center rounded-lg px-2 text-[0.68rem] font-semibold transition-[background-color,color,box-shadow,transform] duration-300 ease-[cubic-bezier(0.22,1,0.36,1)] active:scale-95 {getLocale() ===
			'en'
				? 'bg-primary text-primary-foreground shadow-[0_2px_6px_-1px_var(--brand)]'
				: 'text-muted-foreground hover:bg-card/70 hover:text-foreground'}"
		>
			EN
		</button>
		<button
			type="button"
			onclick={() => setLocale('ar')}
			aria-pressed={getLocale() === 'ar'}
			title={t('nav.languageArabic')}
			class="flex h-7 min-w-8 flex-1 items-center justify-center rounded-lg px-2 text-[0.75rem] font-semibold transition-[background-color,color,box-shadow,transform] duration-300 ease-[cubic-bezier(0.22,1,0.36,1)] active:scale-95 {getLocale() ===
			'ar'
				? 'bg-primary text-primary-foreground shadow-[0_2px_6px_-1px_var(--brand)]'
				: 'text-muted-foreground hover:bg-card/70 hover:text-foreground'}"
		>
			ع
		</button>
	</div>
{:else}
	<div class="flex flex-wrap gap-2" role="group" aria-label={t('nav.language')}>
		<button
			type="button"
			onclick={() => setLocale('en')}
			aria-pressed={getLocale() === 'en'}
			class="inline-flex h-9 items-center gap-2 rounded-xl border px-3 text-sm font-semibold transition-[background-color,color,border-color,box-shadow,transform] duration-300 ease-[cubic-bezier(0.22,1,0.36,1)] active:scale-95 {getLocale() ===
			'en'
				? 'border-primary bg-primary text-primary-foreground shadow-[0_8px_18px_-10px_var(--brand)]'
				: 'border-border bg-card/60 text-muted-foreground hover:border-brand/40 hover:bg-brand/5 hover:text-foreground'}"
		>
			<Languages class="size-4" />
			{t('nav.languageEnglish')}
		</button>
		<button
			type="button"
			onclick={() => setLocale('ar')}
			aria-pressed={getLocale() === 'ar'}
			class="inline-flex h-9 items-center gap-2 rounded-xl border px-3 text-sm font-semibold transition-[background-color,color,border-color,box-shadow,transform] duration-300 ease-[cubic-bezier(0.22,1,0.36,1)] active:scale-95 {getLocale() ===
			'ar'
				? 'border-primary bg-primary text-primary-foreground shadow-[0_8px_18px_-10px_var(--brand)]'
				: 'border-border bg-card/60 text-muted-foreground hover:border-brand/40 hover:bg-brand/5 hover:text-foreground'}"
		>
			{t('nav.languageArabic')}
		</button>
	</div>
{/if}
