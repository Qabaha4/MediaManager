<script lang="ts" module>
	import { type VariantProps, tv } from 'tailwind-variants';
	export const badgeVariants = tv({
		base: 'focus:ring-ring inline-flex select-none items-center gap-1 rounded-full border px-2.5 py-0.5 text-[0.7rem] font-semibold tracking-tight transition-colors focus:ring-2 focus:ring-offset-2 focus:outline-none',
		variants: {
			variant: {
				default: 'bg-primary text-primary-foreground hover:bg-primary/85 border-transparent',
				secondary:
					'bg-secondary text-secondary-foreground hover:bg-secondary/80 border-border/60',
				destructive:
					'bg-destructive text-destructive-foreground hover:bg-destructive/85 border-transparent',
				success: 'bg-success/15 text-success border-success/30',
				outline: 'text-foreground border-border bg-card/50'
			}
		},
		defaultVariants: {
			variant: 'default'
		}
	});

	export type BadgeVariant = VariantProps<typeof badgeVariants>['variant'];
</script>

<script lang="ts">
	import type { WithElementRef } from 'bits-ui';
	import type { HTMLAnchorAttributes } from 'svelte/elements';
	import { cn } from '$lib/utils.js';

	let {
		ref = $bindable(null),
		href,
		class: className,
		variant = 'default',
		children,
		...restProps
	}: WithElementRef<HTMLAnchorAttributes> & {
		variant?: BadgeVariant;
	} = $props();
</script>

<svelte:element
	this={href ? 'a' : 'span'}
	bind:this={ref}
	{href}
	class={cn(badgeVariants({ variant }), className)}
	{...restProps}
>
	{@render children?.()}
</svelte:element>
