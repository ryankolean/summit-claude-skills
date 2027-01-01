#!/usr/bin/env bash
# deploy-guard: Claude Code PreToolUse hook for the Bash tool.
#
# Holds wrangler commands that change production on Cloudflare. When a person
# is present it answers "ask" (Claude Code shows a permission prompt). When the
# session is unattended it answers "deny". Everything else passes through with
# no output and exit 0, which leaves the normal permission flow in charge.
#
# Input:  PreToolUse JSON on stdin (tool_name, tool_input.command, permission_mode).
# Output: {"hookSpecificOutput":{"hookEventName":"PreToolUse",
#          "permissionDecision":"ask"|"deny","permissionDecisionReason":"..."}}
#
# Environment:
#   DEPLOY_GUARD_UNATTENDED   1 forces deny, 0 forces ask (overrides detection)
#   DEPLOY_GUARD_SAFE_ENVS    wrangler env names treated as non-production
#                             (default: "staging preview")
#   DEPLOY_GUARD_PROD_BRANCHES  Pages branches treated as production
#                             (default: "main master production")
#   DEPLOY_GUARD_NO_JQ        1 skips jq and uses the built-in parser (for tests)
#
# Works on bash 3.2 (macOS) and later. jq is used when present; without it a
# small built-in parser reads the three fields this script needs.

LC_ALL=C
set -f

SAFE_ENVS=${DEPLOY_GUARD_SAFE_ENVS:-staging preview}
PROD_BRANCHES=${DEPLOY_GUARD_PROD_BRANCHES:-main master production}
SEP=$'\001'
HELD=''
TOKENS=()

in_list() { # in_list <word> <space separated list>
  local w
  for w in $2; do
    [ "$w" = "$1" ] && return 0
  done
  return 1
}

# Split a shell command string into words. Unquoted ; & | ( ) ` and newlines
# become SEP entries. Single and double quotes group words. Inside double
# quotes, $( and ` still start a new command, as they do in a real shell.
tokenize() {
  local s=$1 n=${#1} i=0 c cur='' has=0 q='' resume=''
  TOKENS=()
  while [ "$i" -lt "$n" ]; do
    c=${s:i:1}
    if [ "$q" = "'" ]; then
      if [ "$c" = "'" ]; then q=''; else cur+=$c; fi
    elif [ "$q" = '"' ]; then
      case $c in
        '"') q='' ;;
        "\\") i=$((i + 1)); cur+=${s:i:1} ;;
        '`')
          [ "$has" = 1 ] && TOKENS+=("$cur")
          TOKENS+=("$SEP"); cur=''; has=0; q=''; resume='`' ;;
        '$')
          if [ "${s:i+1:1}" = '(' ]; then
            [ "$has" = 1 ] && TOKENS+=("$cur")
            TOKENS+=("$SEP"); cur=''; has=0; i=$((i + 1)); q=''; resume=')'
          else
            cur+=$c
          fi ;;
        *) cur+=$c ;;
      esac
    else
      case $c in
        "'" | '"') q=$c; has=1 ;;
        "\\")
          i=$((i + 1))
          if [ "${s:i:1}" != $'\n' ]; then cur+=${s:i:1}; has=1; fi ;;
        ' ' | $'\t')
          [ "$has" = 1 ] && TOKENS+=("$cur")
          cur=''; has=0 ;;
        ';' | '&' | '|' | '(' | ')' | '`' | $'\n')
          [ "$has" = 1 ] && TOKENS+=("$cur")
          TOKENS+=("$SEP"); cur=''; has=0
          # A substitution opened inside double quotes ends: back to the quotes.
          if [ "$c" = "$resume" ]; then q='"'; resume=''; fi ;;
        *) cur+=$c; has=1 ;;
      esac
    fi
    i=$((i + 1))
  done
  [ "$has" = 1 ] && TOKENS+=("$cur")
  return 0
}

# Decide on the arguments that follow the wrangler word. Sets HELD and returns
# 0 when the command is held; returns 1 when it may pass.
check_wrangler_args() {
  local a wenv='' branch='' has_branch=0 remote=0 safe=0
  local has_delete=0 has_secret=0 has_change=0
  local pos=()
  while [ $# -gt 0 ]; do
    a=$1
    shift
    case $a in
      --env=* | -e=*) wenv=${a#*=} ;;
      --env | -e) wenv=${1:-}; shift ;;
      --branch=*) branch=${a#*=}; has_branch=1 ;;
      --branch) branch=${1:-}; has_branch=1; shift ;;
      --dry-run | --dry-run=true | --local | --local=true | --help | -h) safe=1 ;;
      --remote | --remote=true) remote=1 ;;
      --config | -c | --cwd | --env-file | --name | --project-name | --command | --file | \
        --commit-message | --commit-hash | --message | --tag | --var | --define | \
        --compatibility-date | --persist-to | --bookmark | --timestamp)
        shift ;;
      -*) ;;
      *) pos+=("$a") ;;
    esac
  done

  for a in "${pos[@]}"; do
    case $a in
      delete) has_delete=1; has_change=1 ;;
      secret) has_secret=1 ;;
      put | bulk) has_change=1 ;;
    esac
  done

  # Secret changes are always held: there is no local or dry-run form.
  if [ "$has_secret" = 1 ] && [ "$has_change" = 1 ]; then
    HELD='wrangler secret change'
    return 0
  fi

  # Nothing leaves the machine.
  [ "$safe" = 1 ] && return 1

  # Held even when aimed at staging.
  if [ "$has_delete" = 1 ]; then
    HELD='wrangler delete'
    return 0
  fi

  # Aimed at a non-production environment.
  if [ -n "$wenv" ] && in_list "$wenv" "$SAFE_ENVS"; then
    return 1
  fi

  case "${pos[0]:-} ${pos[1]:-} ${pos[2]:-}" in
    'deploy '* | 'publish '*)
      HELD='production deploy (wrangler deploy)' ;;
    'pages deploy '* | 'pages publish '*)
      # Preview only when --branch names a branch that is not a production one.
      if [ "$has_branch" = 1 ] && [ -n "$branch" ] && ! in_list "$branch" "$PROD_BRANCHES"; then
        return 1
      fi
      HELD='production Pages deploy (wrangler pages deploy)' ;;
    'versions deploy '*)
      HELD='production deploy (wrangler versions deploy)' ;;
    'rollback '* | 'deployments rollback '* | 'versions rollback '*)
      HELD='production rollback (wrangler rollback)' ;;
    'd1 execute '*)
      [ "$remote" = 1 ] || return 1
      HELD='remote database write (wrangler d1 execute --remote)' ;;
    'd1 migrations apply')
      [ "$remote" = 1 ] || return 1
      HELD='remote database migration (wrangler d1 migrations apply --remote)' ;;
    'd1 time-travel restore')
      HELD='database restore (wrangler d1 time-travel restore)' ;;
    *) return 1 ;;
  esac
  return 0
}

# Check one simple command (the words between separators).
check_words() {
  local base
  while [ $# -gt 0 ]; do
    case $1 in
      [A-Za-z_]*=*) shift ;;
      sudo | env | time | command | exec | nohup | xargs | then | do | else | if | while | '{' | '!')
        shift
        while [ $# -gt 0 ] && [ "${1#-}" != "$1" ]; do shift; done ;;
      eval)
        shift
        check_command "$*"
        return $? ;;
      sh | bash | zsh | dash | */sh | */bash | */zsh | */dash)
        shift
        while [ $# -gt 0 ] && [ "${1#-}" != "$1" ]; do
          case $1 in
            --*) ;;
            *c*)
              check_command "${2:-}"
              return $? ;;
          esac
          shift
        done
        return 1 ;;
      npx | bunx | pnpx | npm | pnpm | yarn | bun)
        # Package runners: find the wrangler word anywhere after the runner
        # (covers exec, dlx, --filter and a pinned wrangler@4).
        shift
        while [ $# -gt 0 ]; do
          base=${1##*/}
          case $base in wrangler | wrangler@*) break ;; esac
          shift
        done
        break ;;
      *) break ;;
    esac
  done
  [ $# -gt 0 ] || return 1
  base=${1##*/}
  case $base in
    wrangler | wrangler@*) ;;
    *) return 1 ;;
  esac
  shift
  check_wrangler_args "$@"
}

# Check a whole command string: held if any segment is held.
check_command() {
  case $1 in *wrangler*) ;; *) return 1 ;; esac
  local toks seg t
  tokenize "$1"
  toks=("${TOKENS[@]}" "$SEP")
  seg=()
  for t in "${toks[@]}"; do
    if [ "$t" = "$SEP" ]; then
      if [ ${#seg[@]} -gt 0 ]; then
        check_words "${seg[@]}" && return 0
      fi
      seg=()
    else
      seg+=("$t")
    fi
  done
  return 1
}

# Built-in reader for a top-level-ish JSON string field, used without jq.
# Prints the unescaped value; returns 1 when the key is not found.
json_string_field() { # json_string_field <raw> <key>
  local raw=$1 key=$2 rest c out='' i=0 n
  case $raw in *"\"$key\""*) ;; *) return 1 ;; esac
  rest=${raw#*\"$key\"}
  # skip whitespace and the colon
  while :; do
    case $rest in
      ' '* | $'\t'* | $'\n'* | $'\r'* | ':'*) rest=${rest:1} ;;
      *) break ;;
    esac
  done
  [ "${rest:0:1}" = '"' ] || return 1
  rest=${rest:1}
  n=${#rest}
  while [ "$i" -lt "$n" ]; do
    c=${rest:i:1}
    if [ "$c" = '"' ]; then
      printf '%s' "$out"
      return 0
    elif [ "$c" = "\\" ]; then
      i=$((i + 1))
      c=${rest:i:1}
      case $c in
        n) out+=$'\n' ;;
        t) out+=$'\t' ;;
        r) ;;
        u) out+="\\u" ;;
        *) out+=$c ;;
      esac
    else
      out+=$c
    fi
    i=$((i + 1))
  done
  return 1
}

# Prints the reason the session counts as unattended; returns 1 when a person
# is taken to be present.
unattended_cause() {
  case ${DEPLOY_GUARD_UNATTENDED:-} in
    1 | true | yes) printf 'DEPLOY_GUARD_UNATTENDED is set'; return 0 ;;
    0 | false | no) return 1 ;;
  esac
  case ${CI:-} in
    '' | 0 | false) ;;
    *) printf 'CI is set'; return 0 ;;
  esac
  if [ "${CLAUDE_CODE_REMOTE:-}" = true ]; then
    printf 'remote session'
    return 0
  fi
  case $1 in
    default | acceptEdits | plan) return 1 ;;
    dontAsk | bypassPermissions | auto) printf 'permission mode %s does not prompt' "$1"; return 0 ;;
    *) printf 'permission mode is unknown'; return 0 ;;
  esac
}

emit() { # emit <what was held> <permission_mode>
  local cause
  if cause=$(unattended_cause "$2"); then
    printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"deploy-guard: %s refused, session is unattended (%s). A person must run it."}}\n' "$1" "$cause"
  else
    printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"ask","permissionDecisionReason":"deploy-guard: %s changes production. Confirm to run it."}}\n' "$1"
  fi
  exit 0
}

main() {
  local raw tool='' mode='' cmd='' parsed=0
  raw=$(cat)

  # Fast path: nothing to do unless wrangler is mentioned at all.
  case $raw in *wrangler*) ;; *) exit 0 ;; esac

  if [ "${DEPLOY_GUARD_NO_JQ:-}" != 1 ] && command -v jq >/dev/null 2>&1; then
    if tool=$(printf '%s' "$raw" | jq -r '.tool_name // empty' 2>/dev/null) &&
      mode=$(printf '%s' "$raw" | jq -r '.permission_mode // empty' 2>/dev/null) &&
      cmd=$(printf '%s' "$raw" | jq -r '.tool_input.command // empty' 2>/dev/null); then
      parsed=1
    fi
  else
    if tool=$(json_string_field "$raw" tool_name); then
      mode=$(json_string_field "$raw" permission_mode) || mode=''
      if cmd=$(json_string_field "$raw" command); then
        parsed=1
      elif [ "$tool" != Bash ]; then
        parsed=1
      fi
    fi
  fi

  # Fail safe: input mentions wrangler but could not be read. Hold it.
  if [ "$parsed" != 1 ]; then
    emit 'a command deploy-guard could not parse' "$mode"
  fi

  [ "$tool" = Bash ] || exit 0

  if check_command "$cmd"; then
    emit "$HELD" "$mode"
  fi
  exit 0
}

main
