<script lang="ts">
	import { getContext } from 'svelte';
	import type { UserRead } from '$lib/api/api';
	import { t } from '$lib/i18n.svelte';
	const user: () => UserRead = getContext('user');
</script>

<span class="truncate font-semibold">{user().email}</span>
{#if user().is_superuser}
	<span class="truncate text-xs">{t('nav.administrator')}</span>
{:else}
	<span class="truncate text-xs">{t('nav.user')}</span>
{/if}
