# MX NEXUS self-hosted staging
Requires Linux host, Docker Engine and Compose plugin, DNS pointing to host, inbound TCP 80/443. No paid SaaS required. Host resources and connectivity are not provided by this repository.
From checkout:
```sh
export MX_DOMAIN=your-domain.example
export MX_EDU_SETUP_KEY="$(openssl rand -hex 32)"
docker compose -f deploy/compose.yaml up -d --build
docker compose -f deploy/compose.yaml ps
curl -fsS "https://$MX_DOMAIN/api/education/health"
```
Keep setup key private. Bootstrap only via HTTPS as described in education setup. Preserve the environment securely for subsequent deployments. For local synthetic testing without Docker: cd web/react-lab; npm install; npm run build; MX_EDU_DB=:memory: MX_EDU_ALLOWED_ORIGIN=http://localhost:8080 node deploy-server.mjs.
Backup: stop app before copying the entire /data volume (including SQLite WAL files), store encrypted offline, then restart. Restore only with app stopped and test on a separate instance. Never use docker compose down -v on production. Rollback: checkout prior verified commit and rebuild; verify database schema compatibility before rollback.
CI on main builds and tests; it does not automatically deploy to an unspecified host. Public production use is blocked pending independent security review, identity hardening and full social backend. Use synthetic data only.
