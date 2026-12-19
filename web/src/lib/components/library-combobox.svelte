<script lang="ts">
	import { Button } from '$lib/components/ui/button/index.js';
	import * as Command from '$lib/components/ui/command/index.js';
	import * as Popover from '$lib/components/ui/popover/index.js';
	import { cn } from '$lib/utils.js';
	import { tick } from 'svelte';
	import { CheckIcon, ChevronsUpDownIcon } from 'lucide-svelte';
	import { onMount } from 'svelte';
	import { toast } from 'svelte-sonner';
	import client from '$lib/api';
	import type { PublicShow, PublicMovie, LibraryItem } from '$lib/api/api';
	import { invalidateAll } from '$app/navigation';
	import { t } from '$lib/i18n.svelte';

	let {
		media,
		mediaType
	}: {
		media: PublicShow | PublicMovie;
		mediaType: 'tv' | 'movie';
	} = $props();

	let open = $state(false);
	let libraries: LibraryItem[] = $state([]);
	let triggerRef: HTMLButtonElement = $state(null!);
	const value = $derived(!media.library || media.library === '' ? 'Default' : media.library);
	const selectedLabel: string = $derived(
		libraries.find((item) => item.name === value)?.name ?? value
	);
	onMount(async () => {
		const tvLibraries = await client.GET('/api/v1/tv/shows/libraries');
		const movieLibraries = await client.GET('/api/v1/movies/libraries');

		if (mediaType === 'tv') {
			libraries = tvLibraries.data as LibraryItem[];
		} else {
			libraries = movieLibraries.data as LibraryItem[];
		}

		if (!libraries.some((item) => item.name === 'Default')) {
			libraries.push({
				name: 'Default',
				path: 'Default'
			} as LibraryItem);
		}
	});

	async function handleSelect(libraryName: string) {
		open = false;
		await tick();
		triggerRef.focus();
		let response;
		if (mediaType === 'tv') {
			response = await client.POST('/api/v1/tv/shows/{show_id}/library', {
				params: {
					path: { show_id: media.id! },
					query: { library: libraryName }
				}
			});
		} else {
			response = await client.POST('/api/v1/movies/{movie_id}/library', {
				params: {
					path: { movie_id: media.id! },
					query: { library: libraryName }
				}
			});
		}
		if (response.error) {
			toast.error(t('library.updateFailed'));
		} else {
			toast.success(t('library.updatedTo', { name: libraryName }));
			media.library = libraryName;
		}
		await invalidateAll();
	}

	function closeAndFocusTrigger() {
		open = false;
		tick().then(() => {
			triggerRef.focus();
		});
	}
</script>

<Popover.Root bind:open>
	<Popover.Trigger bind:ref={triggerRef}>
		{#snippet child({ props })}
			<Button
				{...props}
				variant="outline"
				class="w-full justify-between sm:w-[220px]"
				role="combobox"
				aria-expanded={open}
			>
				<span class="truncate">{selectedLabel}</span>
				<ChevronsUpDownIcon class="shrink-0 opacity-50" />
			</Button>
		{/snippet}
	</Popover.Trigger>
	<Popover.Content class="w-[calc(100vw-2rem)] p-0 sm:w-[220px]">
		<Command.Root>
			<Command.Input placeholder={t('library.searchPlaceholder')} />
			<Command.List>
				<Command.Empty>{t('library.noneFound')}</Command.Empty>
				<Command.Group value="libraries">
					{#each libraries as item (item.name)}
						<Command.Item
							value={item.name}
							onSelect={() => {
								handleSelect(item.name);
								closeAndFocusTrigger();
							}}
						>
							<CheckIcon class={cn(value !== item.name && 'text-transparent')} />
							{item.name}
						</Command.Item>
					{/each}
				</Command.Group>
			</Command.List>
		</Command.Root>
	</Popover.Content>
</Popover.Root>
