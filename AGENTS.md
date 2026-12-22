# AI-Trader collection

Follow the organization [agent instructions](https://github.com/jpe-ansible/.github/blob/main/AGENTS.md)
and [collection standard](https://github.com/jpe-ansible/.github/blob/main/STANDARD.md).

This repository owns the reusable `jacobpevans.ai_trader` collection. It holds a
Dockerfile, a Compose template and settings. Never copy AI-Trader source into it
and never publish an image of AI-Trader: the project carries no licence file.
Keep inventory and credentials in the consuming repository's runtime inputs.

Run `ansible-lint` and `molecule test -s default` before changing role behavior,
`ansible-playbook -i localhost, tests/front.yml` before changing the front proxy,
and `ansible-playbook -i localhost, tests/egress.yml` before changing the egress proxy.
Keep the network contract that `tests/render.yml` asserts: only the egress proxy
has a route out.

Changes reach `main` through pull requests. Releases stay on `0.x`; agents must
not cut a major release.
