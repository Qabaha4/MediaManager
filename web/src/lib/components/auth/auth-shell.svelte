<script lang="ts">
	import logo from '$lib/images/logo.svg';
	import { Separator } from '$lib/components/ui/separator/index.js';

	import background from '$lib/images/pawel-czerwinski-NTYYL9Eb9y8-unsplash.jpg?enhanced';
	import { PUBLIC_VERSION } from '$env/static/public';
	import { resolve } from '$app/paths';
	import type { Snippet } from 'svelte';
	import LanguageSwitcher from '$lib/components/language-switcher.svelte';
	import { t } from '$lib/i18n.svelte';

	let { children }: { children: Snippet } = $props();
</script>

<div class="grid min-h-dvh lg:grid-cols-[minmax(0,1fr)_minmax(0,1.05fr)]">
	<div
		class="relative flex flex-col gap-4 p-5 pt-[max(1.25rem,env(safe-area-inset-top))] sm:p-6 md:p-10"
	>
		<header class="flex items-center justify-between gap-3">
			<a class="group inline-flex items-center gap-3" href={resolve('/', {})}>
				<span
					class="flex size-11 items-center justify-center rounded-xl border border-brand/25 bg-brand/10 shadow-[inset_0_1px_0_oklch(1_0_0/0.08)]"
				>
					<img alt="" class="size-9 rounded-lg" src={logo} />
				</span>
				<span class="grid leading-tight">
					<span class="font-display text-lg font-bold tracking-[-0.025em]">MediaManager</span>
					<span class="telemetry text-muted-foreground"
						>v{PUBLIC_VERSION} · {t('auth.selfHosted')}</span
					>
				</span>
			</a>
			<LanguageSwitcher compact />
		</header>
		<main class="flex flex-1 items-center justify-center py-8">
			<div class="w-full max-w-sm sm:max-w-md">
				{@render children()}
			</div>
		</main>
		<div class="flex flex-col items-center justify-center gap-3 text-center">
			<a
				target="_blank"
				class="text-sm font-semibold text-primary underline-offset-4 hover:underline"
				href="https://maxdorninger.github.io/MediaManager/latest/troubleshooting/"
			>
				{t('auth.troubleLoggingIn')}
			</a>
			<footer
				class="flex flex-wrap items-center justify-center gap-x-3 gap-y-1 text-xs text-muted-foreground"
			>
				<a
					target="_blank"
					class="underline-offset-4 hover:text-foreground hover:underline"
					href="https://github.com/Qabaha4/MediaManager">{t('auth.githubCurrent')}</a
				>
				<Separator class="h-3" orientation="vertical" />
				<a
					target="_blank"
					class="underline-offset-4 hover:text-foreground hover:underline"
					href="https://github.com/maxdorninger/MediaManager">{t('auth.githubMain')}</a
				>
				<Separator class="h-3" orientation="vertical" />
				<a
					target="_blank"
					class="underline-offset-4 hover:text-foreground hover:underline"
					href="https://github.com/sponsors/maxdorninger">{t('auth.donate')}</a
				>
				<Separator class="h-3" orientation="vertical" />
				<a
					target="_blank"
					class="underline-offset-4 hover:text-foreground hover:underline"
					href="https://unsplash.com/photos/blue-white-and-red-abstract-painting-NTYYL9Eb9y8"
				>
					{t('auth.imageCredit')}
				</a>
			</footer>
		</div>
	</div>
	<div class="relative hidden p-3 lg:block">
		<div class="film-edge relative h-full overflow-hidden rounded-[2rem] bg-black">
			<enhanced:img
				src={background}
				alt=""
				class="absolute inset-0 h-full w-full scale-[1.02] object-cover"
			/>
			<div class="absolute inset-0 bg-gradient-to-t from-black/90 via-black/30 to-black/10"></div>
			<div
				class="absolute inset-0 bg-[radial-gradient(36rem_26rem_at_85%_0%,var(--glow),transparent_65%)]"
			></div>
			<div class="absolute inset-x-0 bottom-0 p-10 text-white xl:p-14">
				<p class="telemetry text-white/60">MediaManager</p>
				<p
					class="mt-3 max-w-[16ch] font-display text-[clamp(2.25rem,3.4vw,3.5rem)] leading-[0.98] font-semibold tracking-[-0.035em] text-balance"
				>
					{t('auth.tagline')}
				</p>
				<p class="mt-4 max-w-sm text-sm leading-relaxed text-white/70">
					{t('auth.taglineDesc')}
				</p>
			</div>
		</div>
	</div>
</div>
