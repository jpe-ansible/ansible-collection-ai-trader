# ai_trader

Deploys the AI-Trader paper-trading platform with Docker Compose. Only the egress
proxy has a route out. See the [collection README](../../README.md) for the network,
the image and every input.

```yaml
- role: jacobpevans.ai_trader.ai_trader
  ai_trader_image: "registry.example.com/ai-trader@sha256:<digest>"
  ai_trader_url: https://trader.example.com
  ai_trader_database_password: "{{ database_password }}"
```
