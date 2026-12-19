<script lang="ts">
	import { Toaster as Sonner, type ToasterProps as SonnerProps } from 'svelte-sonner';
	import { mode } from 'mode-watcher';

	let { ...restProps }: SonnerProps = $props();
</script>

<Sonner
	theme={mode.current}
	class="toaster group font-sans"
	toastOptions={{
		classes: {
			toast: 'group toast group-[.toaster]:rounded-2xl group-[.toaster]:border-border/80 group-[.toaster]:bg-popover group-[.toaster]:text-popover-foreground group-[.toaster]:shadow-[0_24px_50px_-20px_oklch(0_0_0/0.55)] group-[.toaster]:backdrop-blur-xl',
			title: 'group-[.toast]:font-semibold group-[.toast]:tracking-tight',
			description: 'group-[.toast]:text-muted-foreground',
			actionButton:
				'group-[.toast]:rounded-lg group-[.toast]:bg-primary group-[.toast]:font-semibold group-[.toast]:text-primary-foreground',
			cancelButton:
				'group-[.toast]:rounded-lg group-[.toast]:bg-muted group-[.toast]:text-muted-foreground'
		}
	}}
	{...restProps}
/>
