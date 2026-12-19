<script lang="ts">
	import AuthShell from '$lib/components/auth/auth-shell.svelte';

	let { children } = $props();
</script>

<AuthShell>
	{@render children?.()}
</AuthShell>
