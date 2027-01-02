<script lang="ts">
	import { createQuery } from '@tanstack/svelte-query';
	import { db } from '$lib/db';
	import type { Character } from '$lib/schemas';
	import { characterFacts, figureCode } from '$lib/utils';
	import { Button } from '$lib/components/ui/button';
	import * as Card from '$lib/components/ui/card';
	import { Image } from '@unpic/svelte';
	import { ImageOff, Search } from 'lucide-svelte';
    import { createVirtualizer } from '@tanstack/svelte-virtual';
    import { onMount, unmount } from 'svelte';

	let searchQuery = $state('');
    let containerElement = $state<HTMLDivElement | null>(null);
    let itemsPerRow = $state(4); // Default for desktop
    let containerWidth = $state(0);

	const characters = createQuery(() => ({
		queryKey: ['characters'],
		queryFn: db.getAllCharacters
	}));

	const filterLabels = { language: 'Language', type: 'Type', collection: 'Collection' } as const;
	type FilterKey = keyof typeof filterLabels;
	const filterKeys = Object.keys(filterLabels) as FilterKey[];
	// Empty means "All"
	let filters = $state<Record<FilterKey, string>>({ language: '', type: '', collection: '' });

	const sortLabels = { code: 'Code', az: 'A → Z', za: 'Z → A', newest: 'Newest' } as const;
	type Sort = keyof typeof sortLabels;
	let sort = $state<Sort>('code');

	const options = (key: FilterKey) =>
		[...new Set((characters.data || []).map((c) => c[key]).filter((v): v is string => !!v))].sort();

	const activeFilters = $derived(filterKeys.filter((key) => filters[key]).length);
	const clearFilters = () => {
		searchQuery = '';
		for (const key of filterKeys) filters[key] = '';
	};

	// Ignores case and accents, so "pequeno" finds "Pequeño"
	const normalize = (text: string) => text.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase();
	const time = (c: Character) => (c.created_at ? new Date(c.created_at).getTime() : 0);

	const compare: Record<Sort, (a: Character, b: Character) => number> = {
		code: (a, b) => (figureCode(a) || '~').localeCompare(figureCode(b) || '~'),
		az: (a, b) => a.name.localeCompare(b.name),
		za: (a, b) => b.name.localeCompare(a.name),
		newest: (a, b) => time(b) - time(a)
	};

	// Derived state for filtering and sorting
	const filteredCharacters = $derived.by(() => {
		const query = normalize(searchQuery.trim());
		return (characters.data || [])
			.filter(
				(c) =>
					normalize([c.name, figureCode(c), c.collection].join(' ')).includes(query) &&
					filterKeys.every((key) => !filters[key] || c[key] === filters[key])
			)
			.sort(compare[sort]);
	});

    // Group items into rows
    const rows = $derived.by(() => {
        const result = [];
        for (let i = 0; i < filteredCharacters.length; i += itemsPerRow) {
            result.push(filteredCharacters.slice(i, i + itemsPerRow));
        }
        return result;
    });

    const virtualizer = createVirtualizer({
        get count() { return rows.length; },
        getScrollElement: () => containerElement,
        estimateSize: () => 300, // Estimate height of a row
        overscan: 5
    });

    onMount(() => {
        const updateWidth = () => {
            if (containerElement) {
                containerWidth = containerElement.clientWidth;
                if (containerWidth < 640) itemsPerRow = 2; // sm
                else if (containerWidth < 1024) itemsPerRow = 3; // md
                else itemsPerRow = 4; // lg
            }
        };
        
        const resizeObserver = new ResizeObserver(updateWidth);
        if (containerElement) resizeObserver.observe(containerElement);
        updateWidth();

        return () => {
            if (containerElement) resizeObserver.unobserve(containerElement);
        };
    });
</script>

<div class="container mx-auto p-6 max-w-7xl">
	<div class="space-y-8">
        <div class="flex flex-col gap-6 md:gap-8">
            <h1 class="text-3xl md:text-4xl lg:text-5xl font-extrabold tracking-tight">
                My <span class="text-brand-indigo">Characters</span>
            </h1>
            <div class="glass-panel flex items-center space-x-3 max-w-md rounded-full px-5 py-3 transition-all focus-within:ring-2 focus-within:ring-primary/20 shadow-sm">
                <Search class="size-5 text-muted-foreground" />
                <input 
                    type="search" 
                    placeholder="Search by name, code or collection..." 
                    bind:value={searchQuery} 
                    class="flex-1 bg-transparent border-none outline-none text-base placeholder:text-muted-foreground"
                />
            </div>
			{#snippet chip(label: string, active: boolean, select: () => void)}
				<button
					type="button"
					aria-pressed={active}
					onclick={select}
					class="rounded-full border px-3 py-1 text-sm transition-colors {active
						? 'border-transparent bg-brand-indigo text-white'
						: 'border-border bg-surface hover:bg-muted'}"
				>
					{label}
				</button>
			{/snippet}

			<div class="space-y-3">
				{#each filterKeys as key (key)}
					{#if options(key).length > 0}
						<div class="flex flex-wrap items-center gap-2" role="group" aria-label={filterLabels[key]}>
							<span class="w-24 text-sm text-muted-foreground">{filterLabels[key]}</span>
							{@render chip('All', !filters[key], () => (filters[key] = ''))}
							{#each options(key) as option (option)}
								{@render chip(option, filters[key] === option, () => (filters[key] = option))}
							{/each}
						</div>
					{/if}
				{/each}
				<div class="flex flex-wrap items-center gap-2" role="group" aria-label="Sort">
					<span class="w-24 text-sm text-muted-foreground">Sort</span>
					{#each Object.entries(sortLabels) as [value, label] (value)}
						{@render chip(label, sort === value, () => (sort = value as Sort))}
					{/each}
				</div>
				<div class="flex items-center gap-3 text-sm text-muted-foreground">
					<span>
						{filteredCharacters.length} shown{activeFilters
							? ` · ${activeFilters} ${activeFilters === 1 ? 'filter' : 'filters'}`
							: ''}
					</span>
					{#if searchQuery || activeFilters}
						<button type="button" class="underline" onclick={clearFilters}>Clear</button>
					{/if}
				</div>
			</div>
        </div>
	
		{#if characters.isLoading}
			<div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
				{#each Array(8) as _}
					<div class="space-y-4">
	                    <div class="aspect-square w-full rounded-[20px] bg-muted animate-pulse"></div>
	                    <div class="space-y-2">
	                        <div class="h-4 w-2/3 rounded bg-muted animate-pulse"></div>
	                    </div>
	                </div>
				{/each}
			</div>
		{:else if characters.isError}
			<div class="text-center py-20 bg-muted/30 rounded-3xl border border-dashed border-border">
				<p class="text-destructive font-medium">Error loading characters: {characters.error?.message}</p>
				<Button variant="magic" class="mt-4" onclick={() => characters.refetch()}>Retry</Button>
			</div>
		{:else if filteredCharacters.length === 0}
			<div class="text-center py-20 bg-muted/30 rounded-3xl border border-dashed border-border">
				<p class="text-muted-foreground">No characters found.</p>
				<Button variant="secondary" class="mt-4" href="/settings">Add a Collection</Button>
			</div>
		{:else}
			<div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6 pb-24">
				{#each filteredCharacters as character (character.id)}
					<a 
                        href="/character/{character.id}" 
                        class="group" 
                        style="view-transition-name: char-card-{character.id}"
                    >
						<Card.Root class="h-full border-none p-0 bg-surface shadow-sm hover:shadow-md transition-all duration-300 hover:-translate-y-1 rounded-[20px] overflow-hidden">
							<div class="aspect-square relative overflow-hidden">
								{#if character.preview_image || character.gallery_images[0]}
									<Image
										src={character.preview_image || character.gallery_images[0]}
										alt={character.name}
										layout="fullWidth"
										class="object-cover size-full transition-transform duration-700 group-hover:scale-110"
									/>
								{:else}
									<div class="size-full bg-muted flex items-center justify-center">
										<ImageOff class="size-10 text-muted-foreground/50" aria-label="No picture" />
									</div>
								{/if}
                                <div class="absolute inset-0 bg-gradient-to-t from-black/40 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
							</div>
							<Card.Content class="p-4 relative">
								<h3 class="font-bold text-lg truncate group-hover:text-brand-indigo transition-colors">{character.name}</h3>
								{#if figureCode(character)}
									<p class="mt-1 font-mono text-xs text-brand-indigo">{figureCode(character)}</p>
								{/if}
								{#if character.language || character.type}
									<p class="mt-1 truncate text-xs text-muted-foreground">
										{[character.language, character.type].filter(Boolean).join(' · ')}
									</p>
								{/if}
								{#if characterFacts(character)}
									<p class="truncate text-xs text-muted-foreground">{characterFacts(character)}</p>
								{/if}
							</Card.Content>
						</Card.Root>
					</a>
				{/each}
			</div>
		{/if}
	</div>
</div>
