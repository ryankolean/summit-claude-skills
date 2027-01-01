#!/usr/bin/env bash
# Tests for deploy-guard.sh. No framework: feeds sample PreToolUse JSON on
# stdin and checks the decision. Never runs wrangler.
#
#   bash skills/deploy-guard/tests/run.sh
#
# Prints one line per case and a summary. Exits non-zero on any failure.

here=$(cd "$(dirname "$0")" && pwd)
guard="$here/../scripts/deploy-guard.sh"
pass=0
fail=0

json_escape() {
  local s=$1
  s=${s//\\/\\\\}
  s=${s//\"/\\\"}
  s=${s//$'\n'/\\n}
  s=${s//$'\t'/\\t}
  printf '%s' "$s"
}

payload() { # payload <command> [permission_mode] [tool_name]
  printf '{"session_id":"abc123","transcript_path":"/tmp/t.jsonl","cwd":"/tmp/project","permission_mode":"%s","hook_event_name":"PreToolUse","tool_name":"%s","tool_input":{"command":"%s","description":"sample"},"tool_use_id":"toolu_01"}' \
    "${2:-default}" "${3:-Bash}" "$(json_escape "$1")"
}

decision_of() { # reads hook output, prints ask | deny | pass | invalid
  local out=$1
  if [ -z "$out" ]; then
    printf 'pass'
    return
  fi
  case $out in
    '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"ask","permissionDecisionReason":"deploy-guard: '*'"}}') printf 'ask' ;;
    '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"deploy-guard: '*'"}}') printf 'deny' ;;
    *) printf 'invalid' ;;
  esac
}

report() { # report <expected> <got> <exit code> <label>
  if [ "$2" = "$1" ] && [ "$3" = 0 ]; then
    pass=$((pass + 1))
    printf 'ok    %-5s %s\n' "$2" "$4"
  else
    fail=$((fail + 1))
    printf 'FAIL  want=%s got=%s exit=%s  %s\n' "$1" "$2" "$3" "$4"
  fi
}

# run_raw <expected> <label> <stdin> [VAR=value ...]
# The hook runs with a clean environment so the caller's CI or
# DEPLOY_GUARD_* variables cannot change a result.
run_raw() {
  local want=$1 label=$2 input=$3 out rc
  shift 3
  out=$(printf '%s' "$input" | env -i PATH="$PATH" "$@" bash "$guard" 2>/dev/null)
  rc=$?
  report "$want" "$(decision_of "$out")" "$rc" "$label"
}

# t <expected> <command> [permission_mode] [VAR=value ...]
t() {
  local want=$1 cmd=$2 mode=${3:-default} label
  shift 2
  [ $# -gt 0 ] && shift
  label=${cmd//$'\n'/\\n}
  [ "$mode" != default ] && label="$label  [mode=$mode]"
  [ $# -gt 0 ] && label="$label  [$*]"
  run_raw "$want" "$label" "$(payload "$cmd" "$mode")" "$@"
}

echo '# held: deploys'
t ask 'wrangler deploy'
t ask 'wrangler deploy --minify'
t ask 'wrangler deploy --env production'
t ask 'wrangler publish'
t ask 'wrangler versions deploy'
t ask 'wrangler pages deploy ./dist'
t ask 'wrangler pages deploy ./dist --project-name site'
t ask 'wrangler pages deploy ./dist --branch main'
t ask 'wrangler pages deploy ./dist --branch=production'

echo '# held: rollback'
t ask 'wrangler rollback'
t ask 'wrangler rollback 3f2a9c1e --message "bad release"'

echo '# held: D1 remote writes and restore'
t ask 'wrangler d1 execute app-db --remote --command "select 1"'
t ask 'wrangler d1 execute app-db --command "select 1; select 2" --remote'
t ask 'wrangler d1 execute app-db --remote --file ./seed.sql'
t ask 'wrangler d1 migrations apply app-db --remote'
t ask 'wrangler d1 time-travel restore app-db --timestamp 1700000000'

echo '# held: deletes, even with staging'
t ask 'wrangler delete'
t ask 'wrangler delete --env staging'
t ask 'wrangler d1 delete app-db'
t ask 'wrangler kv namespace delete --namespace-id abc'
t ask 'wrangler kv key delete some-key --binding CACHE --env staging'
t ask 'wrangler r2 bucket delete assets'
t ask 'wrangler pages project delete site'

echo '# held: secret changes, even with staging'
t ask 'wrangler secret put API_TOKEN'
t ask 'wrangler secret delete API_TOKEN'
t ask 'wrangler secret bulk ./secrets.json'
t ask 'wrangler secret put API_TOKEN --env staging'
t ask 'wrangler secret bulk ./secrets.json --env=staging'
t ask 'wrangler pages secret put API_TOKEN'
t ask 'wrangler secret put API_TOKEN --local'

echo '# held: npx, pnpm, yarn, bun and pinned forms'
t ask 'npx wrangler deploy'
t ask 'npx wrangler@4 deploy'
t ask 'npx -y wrangler@latest deploy'
t ask 'wrangler@4 deploy'
t ask 'pnpm wrangler deploy'
t ask 'pnpm exec wrangler deploy'
t ask 'pnpm dlx wrangler@4 deploy'
t ask 'pnpm --filter api exec wrangler deploy'
t ask 'yarn wrangler deploy'
t ask 'bunx wrangler deploy'
t ask 'npm exec -- wrangler deploy'
t ask './node_modules/.bin/wrangler deploy'
t ask 'npx wrangler@4 d1 migrations apply app-db --remote'
t ask 'pnpm wrangler secret put API_TOKEN'

echo '# held: chained and wrapped commands'
t ask 'cd x && wrangler deploy'
t ask 'npm run build; wrangler deploy'
t ask 'npm test || wrangler rollback'
t ask 'wrangler deploy | tee deploy.log'
t ask 'wrangler deploy 2>&1 | tail -5'
t ask 'wrangler deploy --env staging && wrangler deploy'
t ask 'wrangler dev & wrangler deploy'
t ask $'npm run build\nwrangler deploy'
t ask 'CLOUDFLARE_ACCOUNT_ID=x wrangler deploy'
t ask 'env NODE_ENV=production wrangler deploy'
t ask 'bash -c "cd x && wrangler deploy"'
t ask 'sh -lc "wrangler deploy"'
t ask 'echo "$(wrangler deploy)"'
t ask 'echo "built $(date)" && wrangler deploy'
t ask 'echo "`wrangler deploy`"'
t ask '(cd api && npx wrangler deploy)'
t ask 'eval "wrangler deploy"'

echo '# allowed: preview, staging, dry run, local, read-only'
t pass 'wrangler dev'
t pass 'npx wrangler dev --port 8787'
t pass 'wrangler deploy --env staging'
t pass 'wrangler deploy --env=staging'
t pass 'wrangler deploy -e staging'
t pass 'wrangler --env staging deploy'
t pass 'wrangler deploy --env preview'
t pass 'wrangler deploy --dry-run'
t pass 'wrangler deploy --dry-run --outdir dist'
t pass 'wrangler pages deploy ./dist --branch feature-x'
t pass 'wrangler pages deploy ./dist --branch=preview'
t pass 'wrangler rollback --env staging'
t pass 'wrangler d1 execute app-db --local --command "select 1"'
t pass 'wrangler d1 execute app-db --command "select 1"'
t pass 'wrangler d1 execute app-db --remote --env staging --command "select 1"'
t pass 'wrangler d1 migrations apply app-db --local'
t pass 'wrangler d1 migrations apply app-db'
t pass 'wrangler d1 migrations apply app-db --remote --env staging'
t pass 'wrangler d1 migrations list app-db --remote'
t pass 'wrangler d1 time-travel info app-db'
t pass 'wrangler d1 time-travel restore app-db --env staging --timestamp 1700000000'
t pass 'wrangler kv key delete some-key --binding CACHE --local'
t pass 'wrangler delete --dry-run'
t pass 'wrangler secret list'
t pass 'wrangler whoami'
t pass 'wrangler tail'
t pass 'wrangler deployments list'
t pass 'wrangler versions upload'
t pass 'wrangler deploy --help'
t pass 'npx wrangler@4 deploy --env staging'
t pass 'pnpm exec wrangler deploy --dry-run'
t pass 'cd x && wrangler deploy --env staging'
t pass 'npm run build && npx wrangler dev'

echo '# allowed: not a wrangler command'
t pass 'ls -la'
t pass 'npm test'
t pass 'git commit -m "add wrangler deploy guard"'
t pass 'echo "wrangler deploy"'
t pass 'grep -r "wrangler deploy" docs'
t pass 'cat wrangler.toml'
t pass 'npm install -D wrangler'
t pass 'npx prettier --write wrangler.toml'
run_raw pass 'Write tool mentioning wrangler deploy is not inspected' \
  '{"permission_mode":"default","hook_event_name":"PreToolUse","tool_name":"Write","tool_input":{"file_path":"/tmp/notes.md","content":"run wrangler deploy"}}'
run_raw pass 'empty stdin' ''

echo '# unattended: deny'
t deny 'wrangler deploy' dontAsk
t deny 'wrangler deploy' bypassPermissions
t deny 'wrangler deploy' auto
t deny 'wrangler deploy' default DEPLOY_GUARD_UNATTENDED=1
t deny 'wrangler deploy' default CI=true
t deny 'wrangler deploy' default CLAUDE_CODE_REMOTE=true
t deny 'cd x && wrangler deploy' dontAsk
t deny 'npx wrangler@4 secret put API_TOKEN --env staging' default DEPLOY_GUARD_UNATTENDED=1
t deny 'wrangler d1 time-travel restore app-db --timestamp 1700000000' bypassPermissions
run_raw deny 'wrangler deploy with no permission_mode field' \
  '{"hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":"wrangler deploy"}}'
t ask 'wrangler deploy' acceptEdits
t ask 'wrangler deploy' plan
t ask 'wrangler deploy' auto DEPLOY_GUARD_UNATTENDED=0
t pass 'wrangler deploy --env staging' dontAsk
t pass 'wrangler dev' default DEPLOY_GUARD_UNATTENDED=1
t pass 'npm test' default CI=true

echo '# configuration'
t pass 'wrangler deploy --env qa' default 'DEPLOY_GUARD_SAFE_ENVS=staging qa'
t ask 'wrangler deploy --env qa'
t ask 'wrangler pages deploy ./dist --branch release' default 'DEPLOY_GUARD_PROD_BRANCHES=main release'

echo '# built-in parser (no jq) and fail safe'
t ask 'wrangler deploy' default DEPLOY_GUARD_NO_JQ=1
t ask 'cd x && npx wrangler@4 deploy' default DEPLOY_GUARD_NO_JQ=1
t ask 'wrangler d1 execute app-db --command "select 1" --remote' default DEPLOY_GUARD_NO_JQ=1
t ask $'npm run build\nwrangler deploy' default DEPLOY_GUARD_NO_JQ=1
t deny 'wrangler deploy' dontAsk DEPLOY_GUARD_NO_JQ=1
t pass 'wrangler deploy --env staging' default DEPLOY_GUARD_NO_JQ=1
t pass 'echo "wrangler deploy"' default DEPLOY_GUARD_NO_JQ=1
run_raw deny 'malformed input mentioning wrangler is held' '{"tool_name":"Bash","tool_input":{"command":"wrangler deploy'
run_raw deny 'malformed input mentioning wrangler is held (no jq)' '{"tool_input":["wrangler deploy"' DEPLOY_GUARD_NO_JQ=1
run_raw pass 'malformed input without wrangler passes' '{"tool_name":"Bash","tool_input":'

total=$((pass + fail))
echo
echo "deploy-guard tests: $total run, $pass passed, $fail failed"
[ "$fail" -eq 0 ]
