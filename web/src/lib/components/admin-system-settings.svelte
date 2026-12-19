<script lang="ts">
	import { onMount } from 'svelte';
	import { toast } from 'svelte-sonner';
	import { Download, LoaderCircle, RefreshCw } from 'lucide-svelte';
	import client from '$lib/api';
	import * as Card from '$lib/components/ui/card/index.js';
	import { Button } from '$lib/components/ui/button/index.js';
	import { Input } from '$lib/components/ui/input/index.js';
	import { Label } from '$lib/components/ui/label/index.js';
	import { resolve } from '$app/paths';
	import { invalidateAll } from '$app/navigation';
	import { t } from '$lib/i18n.svelte';

	type AuditEntry = {
		id: string;
		user_email: string;
		action: string;
		detail: string;
		created_at?: string | null;
	};
	type FolderFile = { name: string; path: string; size: number };

	let auditEntries = $state<AuditEntry[]>([]);
	let folderFiles = $state<FolderFile[]>([]);
	let folderDir = $state('');
	let loadingAudit = $state(true);
	let loadingFiles = $state(true);
	let importing = $state(false);

	function formatSize(bytes: number): string {
		if (bytes < 1024) return `${bytes} B`;
		if (bytes < 1024 ** 2) return `${(bytes / 1024).toFixed(1)} KB`;
		if (bytes < 1024 ** 3) return `${(bytes / 1024 ** 2).toFixed(1)} MB`;
		return `${(bytes / 1024 ** 3).toFixed(2)} GB`;
	}

	// Turn a downloaded filename into a sensible search query.
	function cleanName(path: string): string {
		return path
			.replace(/\.[a-z0-9]{2,4}$/i, '')
			.replace(/[._]+/g, ' ')
			.replace(
				/\b(2160p|1080p|720p|480p|webrip|web-dl|bluray|bdrip|hdtv|x264|x265|hevc|aac|dts|proper|extended|remux)\b/gi,
				''
			)
			.replace(/\s+/g, ' ')
			.trim();
	}

	async function loadAudit() {
		loadingAudit = true;
		const { data, error } = await client.GET('/api/v1/admin/config/audit');
		if (!error && data) auditEntries = data as AuditEntry[];
		loadingAudit = false;
	}

	async function loadFiles() {
		loadingFiles = true;
		const { data, error } = await client.GET('/api/v1/admin/config/download-folder-files');
		if (!error && data) {
			folderFiles = data.files;
			folderDir = data.directory;
		}
		loadingFiles = false;
	}

	async function importConfig(event: Event) {
		const input = event.currentTarget as HTMLInputElement;
		const file = input.files?.[0];
		if (!file) return;
		importing = true;
		try {
			const content = await file.text();
			const { error } = await client.POST('/api/v1/admin/config/backup/config/import', {
				body: { content }
			});
			if (error) {
				toast.error(t('system.importFailed'));
			} else {
				toast.success(t('system.imported'));
				await loadAudit();
				await invalidateAll();
			}
		} catch {
			toast.error(t('system.readFailed'));
		}
		importing = false;
		input.value = '';
	}

	onMount(() => {
		loadAudit();
		loadFiles();
	});
</script>

<Card.Root id="backup">
	<Card.Header>
		<Card.Title>{t('system.backupTitle')}</Card.Title>
		<Card.Description>
			{t('system.backupDesc')}
		</Card.Description>
	</Card.Header>
	<Card.Content class="space-y-4">
		<div class="flex flex-wrap gap-2">
			<Button href="/api/v1/admin/config/backup/database" variant="outline">
				<Download />
				{t('system.dbButton')}
			</Button>
		</div>
		<div class="space-y-1.5">
			<Label for="config-import">{t('system.restoreLabel')}</Label>
			<div class="flex flex-wrap items-center gap-2">
				<Input
					id="config-import"
					type="file"
					accept=".toml,text/plain"
					class="w-full max-w-sm"
					onchange={importConfig}
					disabled={importing}
				/>
				{#if importing}<LoaderCircle class="animate-spin" />{/if}
			</div>
			<p class="text-xs text-muted-foreground">
				{t('system.restoreHint')}
			</p>
		</div>
	</Card.Content>
</Card.Root>

<Card.Root id="download-folder">
	<Card.Header>
		<Card.Title>{t('system.folderTitle')}</Card.Title>
		<Card.Description>
			{#if folderDir}
				{t('system.folderContents')} <code>{folderDir}</code>. {t('system.folderJump')}
			{:else}
				{t('system.waiting')}
			{/if}
		</Card.Description>
	</Card.Header>
	<Card.Content class="space-y-4">
		<div class="flex items-center gap-2">
			<Button variant="outline" size="sm" onclick={loadFiles} disabled={loadingFiles}>
				{#if loadingFiles}<LoaderCircle class="animate-spin" />{:else}<RefreshCw />{/if}
				{t('common.refresh')}
			</Button>
			<span class="text-sm text-muted-foreground">
				{loadingFiles ? t('common.loading') : t('system.fileCount', { count: folderFiles.length })}
			</span>
		</div>
		{#if !loadingFiles && folderFiles.length === 0}
			<p class="text-sm text-muted-foreground">{t('system.emptyFolder')}</p>
		{:else}
			<ul class="divide-y">
				{#each folderFiles as file (file.path)}
					<li class="flex flex-wrap items-center gap-x-3 gap-y-2 py-3">
						<div class="min-w-0 flex-1">
							<p class="truncate text-sm font-medium" title={file.path}>{file.name}</p>
							<p class="text-xs text-muted-foreground">{formatSize(file.size)}</p>
						</div>
						<Button
							size="sm"
							variant="outline"
							href={`${resolve('/dashboard/movies/add-movie', {})}?q=${encodeURIComponent(cleanName(file.path))}`}
						>
							{t('system.addAsMovie')}
						</Button>
						<Button
							size="sm"
							variant="outline"
							href={`${resolve('/dashboard/tv/add-show', {})}?q=${encodeURIComponent(cleanName(file.path))}`}
						>
							{t('system.addAsTv')}
						</Button>
					</li>
				{/each}
			</ul>
		{/if}
	</Card.Content>
</Card.Root>

<Card.Root id="audit-log">
	<Card.Header>
		<Card.Title>{t('system.auditTitle')}</Card.Title>
		<Card.Description>{t('system.auditDesc')}</Card.Description>
	</Card.Header>
	<Card.Content class="space-y-4">
		<Button variant="outline" size="sm" onclick={loadAudit} disabled={loadingAudit}>
			{#if loadingAudit}<LoaderCircle class="animate-spin" />{:else}<RefreshCw />{/if}
			{t('common.refresh')}
		</Button>
		{#if loadingAudit}
			<p class="text-sm text-muted-foreground">{t('system.loadingAudit')}</p>
		{:else if auditEntries.length === 0}
			<p class="text-sm text-muted-foreground">{t('system.noAudit')}</p>
		{:else}
			<ul class="divide-y">
				{#each auditEntries as entry (entry.id)}
					<li class="py-3">
						<p class="text-sm font-medium">
							{entry.action}
							<span class="font-normal text-muted-foreground">
								{t('system.by', { user: entry.user_email || '—' })}
							</span>
						</p>
						{#if entry.detail}
							<p class="truncate text-xs text-muted-foreground" title={entry.detail}>
								{entry.detail}
							</p>
						{/if}
						<p class="text-xs text-muted-foreground">
							{entry.created_at ? new Date(entry.created_at).toLocaleString() : ''}
						</p>
					</li>
				{/each}
			</ul>
		{/if}
	</Card.Content>
</Card.Root>
