<script lang="ts">
	import { Moon, Sun } from 'lucide-svelte';
	import { mode, toggleMode } from 'mode-watcher';
	import { t } from '$lib/i18n.svelte';

	let isDark = $derived(mode.current === 'dark');
	let label = $derived(isDark ? t('nav.switchToLight') : t('nav.switchToDark'));
</script>

<button
	type="button"
	onclick={() => toggleMode()}
	aria-label={label}
	title={label}
	class="group relative flex size-9 shrink-0 items-center justify-center overflow-hidden rounded-xl border border-sidebar-border bg-sidebar-accent/40 text-muted-foreground transition-[background-color,border-color,color,box-shadow,translate,scale] duration-300 ease-[cubic-bezier(0.22,1,0.36,1)] hover:-translate-y-px hover:border-brand/35 hover:bg-sidebar-accent hover:text-foreground focus-visible:ring-2 focus-visible:ring-sidebar-ring focus-visible:outline-none active:scale-95"
>
	<span class="relative flex size-[1.05rem] items-center justify-center">
		<Sun
			class="absolute size-[1.05rem] transition-[rotate,scale,opacity] duration-500 ease-[cubic-bezier(0.22,1,0.36,1)] {isDark
				? 'scale-0 rotate-90 opacity-0'
				: 'scale-100 rotate-0 opacity-100'}"
		/>
		<Moon
			class="absolute size-[1.05rem] transition-[rotate,scale,opacity] duration-500 ease-[cubic-bezier(0.22,1,0.36,1)] {isDark
				? 'scale-100 rotate-0 opacity-100'
				: 'scale-0 -rotate-90 opacity-0'}"
		/>
	</span>
</button>
