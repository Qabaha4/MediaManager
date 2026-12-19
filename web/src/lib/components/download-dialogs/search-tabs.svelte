<script lang="ts">
	import * as Tabs from '$lib/components/ui/tabs';
	import { Button } from '$lib/components/ui/button';
	import { Input } from '$lib/components/ui/input';
	import { Label } from '$lib/components/ui/label';
	import { type Snippet } from 'svelte';

	let {
		tabState = $bindable(),
		isLoading,
		queryOverride = $bindable(),
		onSearch,
		basicModeContent,
		advancedModeHelpText
	}: {
		tabState: string;
		isLoading: boolean;
		queryOverride: string;
		onSearch: () => void;
		basicModeContent: Snippet;
		advancedModeHelpText: string;
	} = $props();
	import { t } from '$lib/i18n.svelte';
</script>

<Tabs.Root class="w-full min-w-0" bind:value={tabState}>
	<Tabs.List>
		<Tabs.Trigger value="basic">{t('dialogs.standardMode')}</Tabs.Trigger>
		<Tabs.Trigger value="advanced">{t('dialogs.advancedMode')}</Tabs.Trigger>
	</Tabs.List>
	<Tabs.Content value="basic">
		<div class="grid w-full items-center gap-1.5">
			{@render basicModeContent()}
		</div>
	</Tabs.Content>
	<Tabs.Content value="advanced">
		<div class="grid w-full items-center gap-1.5">
			<Label for="query-override">{t('dialogs.customQueryLabel')}</Label>
			<div class="flex w-full max-w-sm items-center space-x-2">
				<Input bind:value={queryOverride} id="query-override" type="text" />
				<Button disabled={isLoading} class="w-fit" onclick={onSearch}
					>{t('dialogs.searchTorrents')}</Button
				>
			</div>
			<p class="text-sm text-muted-foreground">
				{advancedModeHelpText}
			</p>
		</div>
	</Tabs.Content>
</Tabs.Root>
