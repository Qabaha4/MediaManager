<script lang="ts">
	import MediaPicture from '$lib/components/media-picture.svelte';
	import { ImageOff } from 'lucide-svelte';
	import type { Snippet } from 'svelte';

	let {
		href,
		title,
		overview,
		media,
		children
	}: {
		href: string;
		title: string;
		overview?: string | null;
		// eslint-disable-next-line @typescript-eslint/no-explicit-any
		media: any;
		children?: Snippet;
	} = $props();
</script>

<!-- eslint-disable-next-line svelte/no-navigation-without-resolve -- href is passed pre-resolved by callers -->
<a {href} class="media-card group">
	<div class="media-card-surface">
		<div class="relative overflow-hidden bg-muted">
			{#if media?.id}
				<MediaPicture {media} class="poster" />
			{:else}
				<div class="flex aspect-[2/3] w-full items-center justify-center text-muted-foreground">
					<ImageOff class="size-10" />
				</div>
			{/if}
			<div
				class="pointer-events-none absolute inset-x-0 bottom-0 h-1/2 bg-gradient-to-t from-black/50 via-black/10 to-transparent opacity-0 transition-opacity duration-500 ease-out group-hover:opacity-100"
			></div>
			{#if media?.library}
				<span
					class="pointer-events-none absolute start-2.5 top-2.5 -translate-y-1 rounded-full border border-white/15 bg-black/55 px-2 py-0.5 text-[0.65rem] font-semibold text-white/90 opacity-0 backdrop-blur-md transition-[opacity,transform] duration-300 ease-out group-hover:translate-y-0 group-hover:opacity-100"
				>
					{media.library}
				</span>
			{/if}
		</div>
		<div class="space-y-1 p-3 sm:p-3.5">
			<h3
				class="line-clamp-1 font-display text-[0.95rem] font-semibold tracking-tight sm:text-base"
				{title}
			>
				{title}
			</h3>
			{#if overview}
				<p class="line-clamp-2 text-xs leading-relaxed text-muted-foreground sm:text-[0.8rem]">
					{overview}
				</p>
			{/if}
			{#if children}
				<div class="pt-1">
					{@render children()}
				</div>
			{/if}
		</div>
	</div>
</a>
