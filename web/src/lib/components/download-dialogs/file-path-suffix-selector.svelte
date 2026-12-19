<script lang="ts">
	import { Label } from '$lib/components/ui/label';
	import * as Select from '$lib/components/ui/select';
	import { saveDirectoryPreview } from '$lib/utils.js';
	import type { Movie, Show } from '$lib/api/api';
	import * as Tabs from '$lib/components/ui/tabs';

	import { Input } from '$lib/components/ui/input';
	import { t } from '$lib/i18n.svelte';
	let {
		media,
		filePathSuffix = $bindable()
	}: {
		media: Movie | Show;
		filePathSuffix: string;
	} = $props();
</script>

{#snippet filePathPreview()}
	<p class="text-sm text-muted-foreground">
		{t('dialogs.suffixNecessary')}
	</p>
	<Label for="file-suffix-display">{t('dialogs.suffixSavedDir')}</Label>
	<p class="text-sm text-muted-foreground" id="file-suffix-display">
		{saveDirectoryPreview(media, filePathSuffix)}
	</p>
{/snippet}

<Tabs.Root value="basic">
	<Tabs.List>
		<Tabs.Trigger value="basic">{t('dialogs.standardMode')}</Tabs.Trigger>
		<Tabs.Trigger value="advanced">{t('dialogs.advancedMode')}</Tabs.Trigger>
	</Tabs.List>
	<Tabs.Content value="basic">
		<div class="grid w-full items-center gap-1.5">
			<Label for="file-suffix">{t('dialogs.suffixLabel')}</Label>
			<Select.Root bind:value={filePathSuffix} type="single">
				<Select.Trigger class="w-full sm:w-[180px]">{filePathSuffix}</Select.Trigger>
				<Select.Content>
					<Select.Item value="">{t('dialogs.suffixNone')}</Select.Item>
					<Select.Item value="2160P">2160p</Select.Item>
					<Select.Item value="1080P">1080p</Select.Item>
					<Select.Item value="720P">720p</Select.Item>
					<Select.Item value="480P">480p</Select.Item>
					<Select.Item value="360P">360p</Select.Item>
				</Select.Content>
			</Select.Root>
			{@render filePathPreview()}
		</div>
	</Tabs.Content>
	<Tabs.Content value="advanced">
		<Label for="file-suffix">{t('dialogs.suffixLabel')}</Label>
		<Input
			type="text"
			class="max-w-sm"
			id="file-suffix"
			bind:value={filePathSuffix}
			placeholder="1080P"
		/>
		{@render filePathPreview()}
	</Tabs.Content>
</Tabs.Root>
