import adapter from '@sveltejs/adapter-node';

/** @type {import('@sveltejs/kit').Config} */
const config = {
	kit: {
		// Standalone Node server for Docker and LXC, see docs/SELF_HOSTING.md
		adapter: adapter()
	}
};

export default config;
