<script lang="ts" module>
	import type { WithElementRef } from 'bits-ui';
	import type { HTMLAnchorAttributes, HTMLButtonAttributes } from 'svelte/elements';
	import { type VariantProps, tv } from 'tailwind-variants';

	export const buttonVariants = tv({
		base: 'focus-visible:ring-brand/60 inline-flex cursor-pointer touch-manipulation items-center justify-center gap-2 rounded-[0.65rem] text-sm font-semibold whitespace-nowrap transition-[transform,background-color,border-color,color,box-shadow,filter] duration-300 ease-[cubic-bezier(0.22,1,0.36,1)] select-none active:scale-[0.975] focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-offset-background focus-visible:outline-none disabled:pointer-events-none disabled:opacity-50 [&_svg]:pointer-events-none [&_svg]:size-4 [&_svg]:shrink-0',
		variants: {
			variant: {
				default:
					'bg-primary text-primary-foreground shadow-[inset_0_1px_0_oklch(1_0_0/0.28),0_8px_20px_-10px_var(--brand)] hover:brightness-105 hover:-translate-y-px active:translate-y-0',
				destructive:
					'bg-destructive text-destructive-foreground shadow-[inset_0_1px_0_oklch(1_0_0/0.22)] hover:brightness-110 hover:-translate-y-px active:translate-y-0',
				outline:
					'border border-border bg-card/60 text-foreground shadow-[inset_0_1px_0_oklch(1_0_0/0.05)] hover:border-brand/50 hover:bg-accent hover:text-accent-foreground',
				secondary:
					'bg-secondary text-secondary-foreground shadow-[inset_0_1px_0_oklch(1_0_0/0.06)] hover:bg-accent',
				ghost: 'text-foreground/75 hover:bg-accent hover:text-accent-foreground',
				link: 'text-primary underline-offset-4 hover:underline'
			},
			size: {
				default: 'h-10 px-4',
				sm: 'h-8 gap-1.5 rounded-lg px-3 text-xs',
				lg: 'h-11 rounded-xl px-6 text-[0.95rem]',
				icon: 'size-10'
			}
		},
		defaultVariants: {
			variant: 'default',
			size: 'default'
		}
	});

	export type ButtonVariant = VariantProps<typeof buttonVariants>['variant'];
	export type ButtonSize = VariantProps<typeof buttonVariants>['size'];

	export type ButtonProps = WithElementRef<HTMLButtonAttributes> &
		WithElementRef<HTMLAnchorAttributes> & {
			variant?: ButtonVariant;
			size?: ButtonSize;
		};
</script>

<script lang="ts">
	import { cn } from '$lib/utils.js';

	let {
		class: className,
		variant = 'default',
		size = 'default',
		ref = $bindable(null),
		href = undefined,
		type = 'button',
		children,
		...restProps
	}: ButtonProps = $props();
</script>

{#if href}
	<a bind:this={ref} class={cn(buttonVariants({ variant, size }), className)} {href} {...restProps}>
		{@render children?.()}
	</a>
{:else}
	<button
		bind:this={ref}
		class={cn(buttonVariants({ variant, size }), className)}
		{type}
		{...restProps}
	>
		{@render children?.()}
	</button>
{/if}
