# AI-Trader Ansible collection

`jacobpevans.ai_trader.ai_trader` deploys the
[AI-Trader](https://github.com/HKUDS/AI-Trader) paper-trading platform with Docker
Compose. Trades are simulated. The role has no broker, wallet or exchange setting.
Docker Engine 28.0 or newer (for the `isolated` gateway mode) and Docker Compose
2.24.4 or newer must already be installed.

## Network

| Container | Networks | Purpose |
| --- | --- | --- |
| `front` | `edge`, `internal` | Publishes the page and API. Refuses registration, sign-up codes, token recovery and password reset. Tells the browser to load content from this address only. |
| `api`, `worker` | `internal` | The application. |
| `db`, `cache` | `internal` | PostgreSQL and Valkey. |
| `egress` | `outside`, `internal` | Forward proxy. Opens port 443 to `ai_trader_egress_domains` and nothing else. |

`internal` has no route out and no address on the host, so the application cannot
reach the host's own services. `edge` has no address translation, so `front` can
answer requests and cannot open connections to the internet.

Every container runs as an unprivileged user with a read-only root filesystem, no
capabilities, no privilege escalation, and memory and process limits.

## Image

The collection publishes no AI-Trader image. The role builds it from the pinned
source on `ai_trader_build_host`, an inventory host with Docker, Buildx and internet
access whose connection user may use Docker, and loads the archive on the application host. The tag is a hash of the
Dockerfile, so the build runs only when that file changes or the image is missing.

To use an image from your own registry instead, set `ai_trader_image` by digest.

## Use

```yaml
- name: Deploy AI-Trader
  hosts: application_hosts
  become: true
  roles:
    - role: jacobpevans.ai_trader.ai_trader
      ai_trader_build_host: builder.example.com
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
| `ai_trader_build_host` | empty | Inventory host that builds the image; required without `ai_trader_image` |
| `ai_trader_build_args` | `{}` | Build arguments: `NPM_CONFIG_REGISTRY`, `PIP_INDEX_URL`, `PIP_TRUSTED_HOST` and Docker's proxy arguments |
| `ai_trader_image` | built image | Image reference with a `sha256` digest |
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
ANSIBLE_ROLES_PATH=roles ansible-playbook -i localhost, tests/image.yml
```

The last three checks need Docker; `tests/image.yml` builds the image.
