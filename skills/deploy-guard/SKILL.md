---
name: deploy-guard
description: >
  A Claude Code PreToolUse hook that stops an agent before it changes
  production on Cloudflare. Agents deploy previews and staging freely; a person
  says yes to production deploys, rollbacks, remote database writes and
  restores, deletes and secret changes. When nobody is there to answer, it
  refuses. Use when the user says "guard my deploys", "ask before deploying",
  "install deploy-guard", "stop Claude deploying to production", or when
  setting up a Cloudflare project that agents will work in.
when_to_use: Setting up or reviewing any project where an agent can run wrangler against a live Cloudflare account.
---

# Deploy guard

An agent should work in preview by default and wait for a person before
anything live. This skill ships one hook script,
`scripts/deploy-guard.sh`, that enforces that for `wrangler`.

The pattern follows the AWS guide for deploying Amplify apps with AI agents:
preview by default, sign-in done by a person, and a yes from a person before
production deploys, deletes and access changes.
https://docs.aws.amazon.com/amplify/latest/userguide/deploy-with-ai-agents.md

## What it does

The hook reads each Bash tool call before it runs.

- Command is on the held list, a person is present: answers `ask`. Claude Code
  shows a permission prompt with a one-line reason.
- Command is on the held list, session is unattended: answers `deny`. Claude
  gets the reason and the command does not run.
- Anything else: prints nothing and exits 0. The normal permission flow stays
  in charge. The hook never answers `allow`, so it cannot widen permissions.

## Commands it holds

| Command | Held unless |
|---|---|
| `wrangler deploy` (and the old `wrangler publish`) | aimed at staging or preview, or `--dry-run` |
| `wrangler pages deploy` | `--branch` names a branch that is not a production branch |
| `wrangler versions deploy` | aimed at staging or preview |
| `wrangler rollback` | aimed at staging or preview |
| `wrangler d1 execute --remote` | aimed at staging or preview |
| `wrangler d1 migrations apply --remote` | aimed at staging or preview |
| `wrangler d1 time-travel restore` | aimed at staging or preview |
| any `wrangler ... delete` | `--dry-run` or `--local` only. Held even with `--env staging` |
| `wrangler secret put`, `delete`, `bulk` (also `pages secret`, `versions secret`) | never. Held even with `--env staging` |

## Commands it lets through

- `wrangler dev`
- anything with `--env staging`, `--env=staging` or `-e staging` (except a
  delete or a secret change)
- anything with `--dry-run` or `--local`
- `wrangler d1 execute` and `wrangler d1 migrations apply` without `--remote`
  (wrangler runs those against the local database)
- `wrangler pages deploy --branch feature-x` (a Pages preview deployment)
- read-only commands: `wrangler d1 time-travel info`, `wrangler secret list`,
  `wrangler deployments list`, `wrangler tail`, `wrangler whoami`
- `wrangler versions upload` (uploads a version without sending traffic to it)
- every command that is not wrangler

## How commands are matched

- The same rules apply however wrangler is started: `wrangler`, `npx wrangler`,
  `npx wrangler@4`, `wrangler@4`, `pnpm wrangler`, `pnpm exec wrangler`,
  `pnpm dlx wrangler`, `yarn wrangler`, `bunx wrangler`, `npm exec -- wrangler`,
  `./node_modules/.bin/wrangler`.
- Chained commands are split on `&&`, `||`, `;`, `|`, `&`, new lines,
  subshells and command substitution. A chain is held if any part is held, so
  `cd x && wrangler deploy` is held.
- `bash -c "..."`, `sh -c "..."` and `eval "..."` are looked inside. Leading
  `VAR=value`, `env`, `sudo`, `time` and `exec` are skipped.
- Quoted text is not a command: `echo "wrangler deploy"` and
  `git commit -m "add wrangler deploy guard"` pass.
- Staging means the wrangler environment is named `staging` or `preview`. Set
  `DEPLOY_GUARD_SAFE_ENVS` to change the list. An environment with any other
  name, and no environment at all, counts as production.
- For Pages, production means no `--branch` (wrangler then uses the current git
  branch, which the hook cannot see) or a `--branch` of `main`, `master` or
  `production`. Set `DEPLOY_GUARD_PROD_BRANCHES` to change the list.

## How it detects an unattended session

The hook treats the session as unattended, and answers `deny`, when any of
these is true. They are checked in this order.

1. `DEPLOY_GUARD_UNATTENDED=1` is set. Set it in the environment of every
   scheduled job, overnight worker or headless run. `DEPLOY_GUARD_UNATTENDED=0`
   does the opposite: it forces `ask` and skips the checks below.
2. `CI` is set to anything other than empty, `0` or `false`.
3. `CLAUDE_CODE_REMOTE` is `true`. Claude Code documents this variable as set
   in remote web environments and not in the local CLI.
4. The `permission_mode` field of the hook input is `dontAsk`,
   `bypassPermissions` or `auto`. These are documented values of a documented
   field. In these modes the person has chosen not to be prompted, so the hook
   does not count on a prompt reaching anyone.
5. The `permission_mode` field is missing or has a value the hook does not
   know. Unsure means refuse.

A person is taken to be present when `permission_mode` is `default`,
`acceptEdits` or `plan` and none of the variables above say otherwise.

Things to know:

- Items 1 and 4 are exact. Items 2 and 3 are heuristics: a person can be
  watching a CI log or a remote session. The hook refuses anyway, because a
  wrong refusal costs one manual command and a wrong deploy costs more.
- If you work in auto mode at your desk and want the prompt instead of a
  refusal, set `DEPLOY_GUARD_UNATTENDED=0` in that shell.
- `claude -p` runs in `default` mode get `ask` from the hook. Claude Code then
  denies the call itself because no one can answer the prompt, and Claude reads
  the reason in the tool result. The result is the same: the command does not
  run.

## Install for one project

1. Copy the script into the project and make it executable:

   ```bash
   mkdir -p .claude/hooks
   cp skills/deploy-guard/scripts/deploy-guard.sh .claude/hooks/deploy-guard.sh
   chmod +x .claude/hooks/deploy-guard.sh
   ```

2. Add the hook to `.claude/settings.json` in the project. If the file already
   has a `hooks.PreToolUse` list, add this entry to it; do not replace the list.

   ```json
   {
     "hooks": {
       "PreToolUse": [
         {
           "matcher": "Bash",
           "hooks": [
             {
               "type": "command",
               "command": "${CLAUDE_PROJECT_DIR}/.claude/hooks/deploy-guard.sh"
             }
           ]
         }
       ]
     }
   }
   ```

3. Commit both files so every session and every teammate gets the guard.

## Install for all projects

1. Copy the script to your user folder:

   ```bash
   mkdir -p ~/.claude/hooks
   cp skills/deploy-guard/scripts/deploy-guard.sh ~/.claude/hooks/deploy-guard.sh
   chmod +x ~/.claude/hooks/deploy-guard.sh
   ```

2. Add the same entry to `~/.claude/settings.json`, with the command set to
   `~/.claude/hooks/deploy-guard.sh`.

3. In every scheduled or overnight job, export `DEPLOY_GUARD_UNATTENDED=1`.

## Check the install

Feed the script a sample call. No wrangler command runs.

```bash
echo '{"permission_mode":"default","tool_name":"Bash","tool_input":{"command":"cd x && wrangler deploy"}}' \
  | .claude/hooks/deploy-guard.sh
```

Expected: one line of JSON with `"permissionDecision":"ask"`. Change
`default` to `dontAsk` and the answer is `"deny"`. Change the command to
`wrangler dev` and there is no output.

Run the full test suite from this repo:

```bash
bash skills/deploy-guard/tests/run.sh
```

## Settings

| Variable | Default | Effect |
|---|---|---|
| `DEPLOY_GUARD_UNATTENDED` | unset | `1` always refuses held commands, `0` always asks |
| `DEPLOY_GUARD_SAFE_ENVS` | `staging preview` | wrangler environment names that are not production |
| `DEPLOY_GUARD_PROD_BRANCHES` | `main master production` | Pages branches that are production |

## Requirements

- bash 3.2 or later (the version macOS ships).
- `jq` is used when it is installed. Without it the script reads the input with
  a small built-in parser.
- If the input mentions wrangler and cannot be read, the command is held.

## Limits

- It only sees the command text. A deploy hidden behind `npm run deploy`, a
  Makefile target, a shell alias, a script file or a variable
  (`$CMD deploy`) is not seen. Keep deploy scripts out of agent allow lists,
  or name them so a permission rule can catch them.
- Only the Bash tool is inspected.
- Deploys that run from GitHub Actions when a pull request merges are not
  covered. Protect those with branch protection and required reviews.
- Text inside a heredoc is read as commands, so writing a file whose lines
  start with `wrangler deploy` through a heredoc is held. Answer the prompt,
  or use a file tool.
- Other remote writes (for example `wrangler kv key put` or
  `wrangler r2 object put`) are not on the held list.
- A hook is a guard rail for a cooperative agent, not a security boundary.
  Scope the Cloudflare API token an agent can reach as well.
