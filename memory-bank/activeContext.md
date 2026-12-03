# Active Context — solmulti

Last updated: 2026-12-03

## Current focus

Foundation. No application code exists yet. The project folder holds only `.git`, the agent skill copies and this memory bank.

## Recent changes, 2026-12-03

- Registered two MCP servers in the Cline settings file: `solana-mcp` and `coingecko-docs`. Backups sit beside the file.
- Installed the `solana-dev` skill, version 2.8.0, into `.agents/skills` and `.claude/skills`.
- Verified the core mechanic on mainnet. Token-2022 mints carry a `scaledUiAmountConfig` extension. Live multipliers: KOx 1.0226, SPYx 1.0057, QQQx 1.0027. TSLAx, VZx and MOx read 1.
- Collected the hackathon rules. Deadline 2026-12-15, 23:59:59 UTC. Four tracks. Consumer Apps is the primary target.
- Decided the build shape: static frontend plus Python functions on Vercel, with secrets in Vercel environment variables.
- Wrote the memory bank.
- Repaired the git index. The file held zero bytes, so every git command failed. The index is rebuilt and 81 entries are staged.
- Added `.gitignore` for Python caches, `.venv`, `.vercel`, `.env` files and OS noise.

## Next steps, in order

1. Create the Vercel project settings file and the dependency file.
2. Build one Python function that returns the multiplier for a mint. Prove the read path from inside the app.
3. Build `/api/assets`. Join CoinGecko RWA market data with the multiplier read.
4. Build the three static pages against that response.
5. Build `/api/wallet`.
6. Add caching and the stale markers.
7. Record the demo video and write the two submission answers.

## Open decisions

- **RPC provider.** Undecided. It must allow Token-2022 reads and owner lookups on a free tier. A key is required.
- **CoinGecko key transport.** Header or query parameter. Confirm against the authentication page.
- **Plan tier.** The Analyst plan must cover the RWA endpoints. Claim it and verify.
- **Multiplier history.** Compute from mint snapshots, or show CoinGecko chart data with the multiplier overlaid.
- **Product name.** `solmulti` is the folder name, not a brand. The submission needs a name and a one-line pitch.

## Working preferences

- Plan before code. Confirm the approach on anything that touches the data model.
- Minimal, focused changes. No refactoring without a request.
- Strict typing in Python. Descriptive names in JavaScript.
- No test files or test harnesses in the source tree. Validate in a scratch folder.
- No commits by the agent. The user commits.
- No screenshots for UI verification. Read the code and the responses.

## Learnings

- The public RPC endpoint is unusable for this product. Rate limits and blocked methods arrive fast.
- The pending multiplier timestamp is the best explanation device. It shows the mechanic as a process, not a fact.
- Not every xStock carries a live multiplier. Several read exactly 1.0. The list must not imply uniform behaviour.
- CoinGecko holds a dedicated RWA API, not just coin endpoints. It maps assets to issuers and to on-chain addresses.
- Jupiter documentation states the rebase plainly, in one sentence. Our product supplies the missing visual layer.
