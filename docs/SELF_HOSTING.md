# Self-hosting OpenFable Plus

OpenFable runs entirely in the browser. The server only delivers the app;
registries and characters are stored in each browser, so there is nothing to
back up on the server and no data shared between devices.

## Proxmox (LXC container)

Run in the Proxmox host shell. It asks a few questions, creates the container
and starts the app:

```bash
bash -c "$(curl -fsSL https://raw.githubusercontent.com/dolcetheleche/proxmox-scripts/main/ct/openfable.sh)"
```

To update, run `update` in the container's console. More in
[proxmox-scripts](https://github.com/dolcetheleche/proxmox-scripts#openfable).

## Docker

```bash
git clone https://github.com/dolcetheleche/openfableplus.git
cd openfableplus
docker compose up -d --build
```

The app is then at `http://<host>:3000`.

To update:

```bash
git pull
docker compose up -d --build
```

### Settings

Put these in a `.env` file next to `docker-compose.yml`:

| Variable | Default | Meaning |
|---|---|---|
| `OPENFABLE_PORT` | `3000` | Port on the host |
| `PUBLIC_DEFAULT_REGISTRY_URL` | [static/registry.json](../static/registry.json) in this repo | Registry loaded the first time a browser opens the app. Browsers that already have a registry keep theirs; add others under **Settings**. |

A registry on another domain must send `Access-Control-Allow-Origin`.
`raw.githubusercontent.com` does.

## HTTPS is needed to write tags

Browsers only allow Web NFC on HTTPS pages, and only Chrome on Android supports
it. Over plain `http://<host>:3000` you can browse and copy codes, but the
**Write to Tag** button is replaced by manual instructions.

Put the app behind a reverse proxy or tunnel with a valid certificate. With
Cloudflare Tunnel, add a public hostname that points to `http://<host>:3000`.
The app has no login, so anyone who knows the hostname can open it.

## Without Docker

Needs Node.js 22.

```bash
npm ci
npm run build
HOST=0.0.0.0 PORT=3000 node build
```

`@sveltejs/adapter-node` is pinned to version 5 because version 6 requires
SvelteKit 3.
