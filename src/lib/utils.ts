import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
	return twMerge(clsx(inputs));
}

// eslint-disable-next-line @typescript-eslint/no-explicit-any
export type WithoutChild<T> = T extends { child?: any } ? Omit<T, "child"> : T;
// eslint-disable-next-line @typescript-eslint/no-explicit-any
export type WithoutChildren<T> = T extends { children?: any } ? Omit<T, "children"> : T;
export type WithoutChildrenOrChild<T> = WithoutChildren<WithoutChild<T>>;
export type WithElementRef<T, U extends HTMLElement = HTMLElement> = T & { ref?: U | null };

/** "30 min · Age 3–5 · 9 tracks", leaving out what isn't known. */
export function characterFacts(c: { duration?: string; age?: string; track_count?: number }): string {
	return [
		c.duration,
		c.age && `Age ${c.age}`,
		c.track_count && `${c.track_count} ${c.track_count === 1 ? 'track' : 'tracks'}`
	]
		.filter(Boolean)
		.join(' · ');
}

/** "K0126" for a FABA tag record (02190530 + figure number + 00), otherwise "". */
export function figureCode(c: { nfc_payload?: string }): string {
	const match = c.nfc_payload?.match(/^02190530(\d{4})00$/);
	return match ? `K${match[1]}` : '';
}
