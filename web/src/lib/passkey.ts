// Helpers for WebAuthn passkey flows (registration + passwordless login).

export function base64UrlToBytes(value: string): Uint8Array {
	const padded = value.replace(/-/g, '+').replace(/_/g, '/');
	const padding = '='.repeat((4 - (padded.length % 4)) % 4);
	const binary = atob(padded + padding);
	return Uint8Array.from(binary, (c) => c.charCodeAt(0));
}

export function bytesToBase64Url(bytes: ArrayBuffer | Uint8Array): string {
	const view = bytes instanceof Uint8Array ? bytes : new Uint8Array(bytes);
	let binary = '';
	for (const b of view) binary += String.fromCharCode(b);
	return btoa(binary).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}

/** Decode the base64url byte fields in WebAuthn options for navigator.credentials. */
export function decodeOptions<T extends Record<string, unknown>>(options: T): T {
	const copy = structuredClone(options) as Record<string, unknown>;
	if (typeof copy.challenge === 'string') {
		copy.challenge = base64UrlToBytes(copy.challenge);
	}
	const user = copy.user as Record<string, unknown> | undefined;
	if (user && typeof user.id === 'string') {
		user.id = base64UrlToBytes(user.id);
	}
	for (const key of ['excludeCredentials', 'allowCredentials'] as const) {
		const list = copy[key] as Record<string, unknown>[] | undefined;
		if (Array.isArray(list)) {
			for (const item of list) {
				if (typeof item.id === 'string') item.id = base64UrlToBytes(item.id);
			}
		}
	}
	return copy as T;
}

/** Serialize a credential for the backend (uses toJSON when available). */
export function credentialToJSON(credential: Credential): Record<string, unknown> {
	const anyCred = credential as Credential & { toJSON?: () => Record<string, unknown> };
	if (typeof anyCred.toJSON === 'function') return anyCred.toJSON();

	// Fallback for browsers without Credential.prototype.toJSON (older Safari).
	const convert = (value: unknown): unknown => {
		if (value instanceof ArrayBuffer) return bytesToBase64Url(value);
		if (ArrayBuffer.isView(value))
			return bytesToBase64Url(
				value.buffer.slice(value.byteOffset, value.byteOffset + value.byteLength) as ArrayBuffer
			);
		if (Array.isArray(value)) return value.map(convert);
		if (value && typeof value === 'object') {
			return Object.fromEntries(
				Object.entries(value as Record<string, unknown>).map(([k, v]) => [k, convert(v)])
			);
		}
		return value;
	};
	return convert({
		id: credential.id,
		rawId: (credential as PublicKeyCredential).rawId,
		type: credential.type,
		response: (credential as PublicKeyCredential).response
	}) as Record<string, unknown>;
}

export const passkeySupported =
	typeof window !== 'undefined' && 'PublicKeyCredential' in window && !!window.isSecureContext;
