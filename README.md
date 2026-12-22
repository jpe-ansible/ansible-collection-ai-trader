# AI-Trader Ansible collection

`jacobpevans.ai_trader.ai_trader` deploys the
[AI-Trader](https://github.com/HKUDS/AI-Trader) paper-trading platform with Docker
Compose. Trades are simulated. The role has no broker, wallet or exchange setting.
Docker Engine 28.0 or newer (for the `isolated` gateway mode) and Docker Compose
2.24.4 or newer must already be installed.

## Network

| Container | Networks | Purpose |
| --- | --- | --- |
| `front` | `edge`, `internal` | Publishes the page and API. Refuses registration, sign-up codes, token recovery and password reset. |
| `api`, `worker` | `internal` | The application. |
| `db`, `cache` | `internal` | PostgreSQL and Valkey. |
| `egress` | `outside`, `internal` | Forward proxy. Opens port 443 to `ai_trader_egress_domains` and nothing else. |

`internal` has no route out and no address on the host, so the application cannot
reach the host's own services. `edge` has no address translation, so `front` can
answer requests and cannot open connections to the internet.

Every container runs as an unprivileged user with a read-only root filesystem, no
capabilities, no privilege escalation, and memory and process limits.

## Image

The collection publishes no AI-Trader image. Build one from the pinned source and
push it to a private registry:

```sh
docker buildx build --push --tag registry.example.com/ai-trader:011f8913 roles/ai_trader/files/image
```

Set `ai_trader_image` to the result, by digest.

## Use

```yaml
- name: Deploy AI-Trader
  hosts: application_hosts
  become: true
  roles:
    - role: jacobpevans.ai_trader.ai_trader
      ai_trader_image: "registry.example.com/ai-trader@sha256:<digest>"
      ai_trader_url: https://trader.example.com
      ai_trader_database_password: "{{ database_password }}"
      ai_trader_agents:
        - name: momentum
          password: "{{ momentum_password }}"
```

The role creates each entry of `ai_trader_agents` from inside the application
container, because the published address refuses registration. An account that
exists is left alone. Agents log in with their name and password at
`/api/claw/agents/login`.

## Inputs

| Variable | Default | Contract |
| --- | --- | --- |
| `ai_trader_image` | required | Image reference with a `sha256` digest |
| `ai_trader_url` | required | HTTPS address of the page; the only allowed browser origin |
| `ai_trader_database_password` | required | At least 24 letters or digits |
| `ai_trader_agents` | `[]` | Trading accounts, each with `name` and `password` |
| `ai_trader_egress_domains` | market-data hosts | Squid `dstdomain` entries the proxy may open |
| `ai_trader_bind_address`, `ai_trader_port` | `0.0.0.0`, `8080` | Published address |
| `ai_trader_project_dir`, `ai_trader_data_dir` | `/opt/ai-trader`, `/srv/ai-trader` | Compose project and database files |

## Check

```sh
ansible-lint
molecule test -s default
ansible-playbook -i localhost, tests/front.yml
ansible-playbook -i localhost, tests/egress.yml
```

The last two checks need Docker.
