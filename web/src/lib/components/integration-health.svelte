<script lang="ts">
	import { onMount } from 'svelte';
	import client from '$lib/api';
	import { t } from '$lib/i18n.svelte';

	type Check = { name: string; enabled: boolean; status: string; message?: string };

	let checks = $state<Check[]>([]);
	let loaded = $state(false);

	async function load() {
		const { data, error } = await client.GET('/api/v1/admin/config/health');
		if (!error && data) {
			checks = data.checks as Check[];
			loaded = true;
		}
	}

	function dotClass(status: string): string {
		if (status === 'ok') return 'bg-success';
		if (status === 'error') return 'bg-destructive';
		return 'bg-muted-foreground/40';
	}

	onMount(() => {
		load();
		const interval = setInterval(load, 60000);
		return () => clearInterval(interval);
	});
</script>

{#if loaded && checks.length > 0}
	<div class="flex flex-wrap items-center gap-2" aria-label={t('health.title')}>
		<span class="me-1 text-xs font-medium text-muted-foreground">{t('health.integrations')}</span>
		{#each checks as check (check.name)}
			<span
				class="inline-flex items-center gap-2 rounded-full border border-border/70 bg-card/60 px-3 py-1 text-xs font-medium"
				title={check.message || check.status}
			>
				<span class="relative flex size-1.5">
					{#if check.status === 'ok'}
						<span
							class="absolute inline-flex size-full animate-ping rounded-full bg-success opacity-50"
						></span>
					{/if}
					<span class="relative inline-flex size-1.5 rounded-full {dotClass(check.status)}"></span>
				</span>
				{check.name}
				<span class="text-muted-foreground">
					{check.status === 'disabled'
						? t('health.off')
						: check.status === 'ok'
							? t('health.ok')
							: check.status === 'error'
								? t('health.error')
								: check.status}
				</span>
			</span>
		{/each}
	</div>
{/if}
