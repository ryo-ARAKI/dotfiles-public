# The SSH config owns the Ollama forward. NVFP4 uses a separate master.
function __dgx_socket --argument-names port
    set -l dir "$XDG_RUNTIME_DIR"
    set -l uid (id -u)
    or return 1
    test -n "$dir"; or set dir /run/user/$uid
    if not string match -q '/*' -- "$dir"
        echo "ランタイムディレクトリには絶対パスが必要です: $dir" >&2
        return 1
    end
    set -l mode (command stat -c '%u:%a' -- "$dir")
    if not test -d "$dir"; or test -L "$dir"; or test "$mode" != "$uid:700"
        echo "安全なランタイムディレクトリを確認できません: $dir" >&2
        return 1
    end
    set -l sock "$dir/codex-dgx-local.sock"
    if test "$port" = 18432
        set sock "$dir/codex-dgx-nvfp4.sock"
    end
    if test -e "$sock"; and not test -S "$sock" -a -O "$sock"; or test -L "$sock"
        echo "専用ソケットの種類または所有者を確認できません: $sock" >&2
        return 1
    end
    echo "$sock"
end

function __dgx_tunnel --argument-names action port
    set -l sock (__dgx_socket "$port")
    or return 1
    set -l host spark-ollama-codex
    test "$port" != 18432; or set host dgx
    $action "$sock" "$port" "$host" $argv[3..]
end

function __dgx_locked --argument-names action port
    set -l sock (__dgx_socket "$port")
    or return 1
    if test -e "$sock.lock"; and not test -f "$sock.lock" -a -O "$sock.lock"; or test -L "$sock.lock"
        echo "ロックファイルを確認できません: $sock.lock" >&2
        return 1
    end
    # Pass the same runtime directory even when the caller set a fish-local variable.
    set -lx XDG_RUNTIME_DIR (path dirname "$sock")
    # Close the lock descriptor before SSH forks its long-lived master.
    command flock --close --timeout 15 --conflict-exit-code 75 "$sock.lock" (status fish-path) --no-config -c \
        'source "$argv[1]"; and __dgx_tunnel $argv[2..]' (status filename) "$action" "$port"
    set -l rc $status
    if test $rc -eq 75
        echo '別の端末で SSH 接続を処理中です。しばらく待って再試行してください。' >&2
    end
    return $rc
end

function __dgx_master_pid --argument-names sock host
    set -l check (command timeout 5 ssh -S "$sock" -O check "$host" 2>&1)
    or return 1
    test (count $check) -gt 0; or return 1
    string match -rg '^Master running \(pid=([0-9]+)\)' -- $check
end

function __dgx_listeners --argument-names port
    command ss -H -ltnp "sport = :$port"
    or begin
        echo "ss で $port の待受を確認できません。" >&2
        return 1
    end
end

function __dgx_verify_forward --argument-names sock port host
    # A live master alone does not establish who owns the IPv4 listener.
    set -l pid (__dgx_master_pid "$sock" "$host")
    and set -l listeners (__dgx_listeners "$port")
    and test (count $listeners) -eq 1
    and string match -qr -- " 127\.0\.0\.1:$port\s.*pid=$pid," "$listeners"
    or begin
        echo "専用 SSH と 127.0.0.1:$port の待受が一致しません。ss -ltnp で転送元を確認してください。" >&2
        return 1
    end
end

function __dgx_api --argument-names endpoint filter
    set -l body (command curl -q --noproxy '*' -fsS --max-time 10 "http://127.0.0.1:11434/api/$endpoint")
    and printf '%s\n' $body | command jq -sr "if length == 1 then .[0] | ($filter) else error(\"invalid response\") end"
    or begin
        set -l rc $status
        echo "Ollama の /api/$endpoint を確認できません。" >&2
        return $rc
    end
end

function __dgx_remove_stale --argument-names sock
    # Only ECONNREFUSED proves there is no listener. Never parse localized SSH errors.
    command python3 -I -c '
import os, socket, stat, sys
path = sys.argv[1]
before = os.lstat(path)
if not stat.S_ISSOCK(before.st_mode) or before.st_uid != os.getuid():
    sys.exit(1)
with socket.socket(socket.AF_UNIX) as probe:
    probe.settimeout(1)
    try:
        probe.connect(path)
    except ConnectionRefusedError:
        if os.path.samestat(before, os.lstat(path)):
            os.unlink(path)
            sys.exit(0)
sys.exit(1)
' "$sock"
end

function __dgx_connect --argument-names sock port host
    if not __dgx_master_pid "$sock" "$host" >/dev/null
        set -l listeners (__dgx_listeners "$port")
        or return 1
        if test (count $listeners) -gt 0
            echo "$port は使用中です。ss -ltnp で確認し、手動転送なら起動した端末で終了してから再試行してください。" >&2
            return 1
        end
        if test -e "$sock"; or test -L "$sock"
            if not __dgx_remove_stale "$sock"
                echo "専用ソケットの状態を判定できません: $sock" >&2
                return 1
            end
        end
        set -l forward
        if test "$port" = 18432
            set forward -L 127.0.0.1:18432:127.0.0.1:18432 -o ServerAliveInterval=15 -o ServerAliveCountMax=3
        end
        command ssh -4 -fNM -S "$sock" -o ExitOnForwardFailure=yes -o ConnectTimeout=10 $forward "$host"
        or begin
            set -l rc $status
            echo "SSH 転送に失敗しました。接続設定と $port の使用状況を確認してください。" >&2
            return $rc
        end
    end
    __dgx_verify_forward "$sock" "$port" "$host"
end

function __dgx_version
    __dgx_api version '
        if .version | type == "string" and test("^[0-9]+[.][0-9]+[.][0-9]+")
        then "Ollama " + .version else error("invalid version") end'
end

function dgx-connect
    __dgx_locked __dgx_connect 11434
    or return $status
    __dgx_version
end

function __dgx_disconnect --argument-names sock port host
    __dgx_verify_forward "$sock" "$port" "$host"
    or return 1
    command timeout 5 ssh -S "$sock" -O exit "$host"
end

function dgx-disconnect
    if not set -q argv[1]
        __dgx_locked __dgx_disconnect 11434
    else if test (count $argv) -eq 1; and test "$argv[1]" = --nvfp4
        __dgx_locked __dgx_disconnect 18432
    else
        echo 'dgx-disconnect [--nvfp4]' >&2
        return 2
    end
end

function __dgx_tags
    __dgx_api tags '
        if .models | type == "array" and all(.[]; .name | type == "string" and length > 0 and (test("[[:space:][:cntrl:]]") | not))
        then .models[].name else error("invalid models") end'
end

function dgx-models
    dgx-connect >/dev/null
    or return $status
    __dgx_tags
end

function dgx-status
    command ssh dgx 'ollama ps && free -h && nvidia-smi && ~/.local/bin/dgx-muse status'
end

function dgx-muse-stop
    if test (count $argv) -ne 1; or not contains -- "$argv[1]" --bf16 --nvfp4
        echo 'dgx-muse-stop --bf16 | --nvfp4' >&2
        return 2
    end
    command ssh dgx "~/.local/bin/dgx-muse stop "(string sub -s 3 -- "$argv[1]")
end

function __dgx_check_args --argument-names mode
    set -e argv[1]
    # Keep the verified model, local endpoint and interactive approval policy.
    while set -q argv[1]
        set -l arg $argv[1]
        set -e argv[1]
        switch "$arg"
            case --
                break
            case --effort '--effort=*'
                test "$mode" = flint; or return 1
                continue
            case '-m*' '-p*' '-s*' '-a*' --model '--model=*' --profile '--profile=*' \
                --oss '--local-provider*' '--remote*' --cloud --env '--env=*' \
                '--add-dir*' '-C*' '--cd*' --worktree --dangerously-bypass-hook-trust --approve-for-me '--approvals-reviewer*' \
                '--sandbox*' '--ask-for-approval*' --yolo --dangerously-bypass-approvals-and-sandbox
                return 1
            case -c --config
                set -q argv[1]; or return 1
                set arg "$argv[1]"
                set -e argv[1]
            case '-c*' '--config=*'
                set arg (string replace -r '^(-c=?|--config=)' '' -- "$arg")
            case '*'
                continue
        end
        string match -qr '^\s*(model|model_providers?|oss_provider|approval_policy|approvals_reviewer|default_permissions|permissions|sandbox_mode|sandbox_workspace_write)\s*[.=]' -- "$arg"
        and return 1
        if test "$mode" != flint; and string match -qr '^\s*(model|plan_mode)_reasoning_effort\s*=' -- "$arg"
            return 1
        end
    end
    return 0
end

function __dgx_tag --argument-names tag
    set -l tags (__dgx_tags)
    or return $status
    if not contains -- "$tag" $tags
        echo "DGX に $tag がありません。dgx-models で確認してください。" >&2
        return 1
    end
    __dgx_tunnel __dgx_verify_forward 11434
end

function __dgx_check_int4 --argument-names sock port host
    command ssh -T -S "$sock" -o ProxyCommand=false -o ClearAllForwardings=yes "$host" \
        'test ! -x ~/.local/bin/dgx-muse || ~/.local/bin/dgx-muse check-int4' </dev/null
end

function __dgx_managed --argument-names sock port host mode
    set -e argv[1..4]
    set -lx XDG_RUNTIME_DIR (path dirname "$sock")
    set -l unset_env
    if test "$mode" = nvfp4
        set unset_env -u OLLAMA_HOST -u CODEX_OSS_BASE_URL -u CODEX_OSS_PORT -u OPENAI_API_KEY -u CODEX_API_KEY
    end
    # Keep the terminal for Codex. EOF on the separate SSH channel releases the
    # reservation. ProxyCommand=false forbids reconnecting outside this master.
    command env $unset_env python3 -I -c '
import signal, subprocess, sys

sock, host, mode = sys.argv[1:4]
ssh = ["ssh", "-T", "-S", sock, "-o", "ProxyCommand=false", "-o", "ClearAllForwardings=yes",
       host, "exec ~/.local/bin/dgx-muse session " + mode]

def cancel(sig, frame):
    raise SystemExit(128 + sig)

def finish(proc):
    try:
        proc.wait(timeout=4)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()

signal.signal(signal.SIGINT, cancel)
signal.signal(signal.SIGHUP, cancel)
signal.signal(signal.SIGTERM, cancel)
lease = subprocess.Popen(ssh, stdin=subprocess.PIPE, stdout=subprocess.PIPE, start_new_session=True)
try:
    if lease.stdout.readline() != b"READY\n":
        lease.stdin.close()
        finish(lease)
        if lease.returncode == 127:
            print("DGX の ~/.local/bin/dgx-muse を確認してください。", file=sys.stderr)
        elif lease.returncode != 1:
            print("DGX の予約を確認できません。dgx-status で再確認してください。", file=sys.stderr)
        sys.exit(lease.returncode or 1)
    # Ctrl-C now belongs to the foreground Codex client.
    signal.signal(signal.SIGINT, lambda *_: None)
    child = subprocess.Popen(sys.argv[4:])
    try:
        while lease.poll() is None:
            try:
                rc = child.wait(timeout=0.25)
                sys.exit(rc if rc >= 0 else 128 - rc)
            except subprocess.TimeoutExpired:
                pass
        print("DGX の予約が切れました。dgx-status で再確認してから起動してください。", file=sys.stderr)
        sys.exit(255)
    finally:
        if child.poll() is None:
            child.terminate()
            finish(child)
finally:
    lease.stdin.close()
    finish(lease)
' "$sock" "$host" "$mode" (status fish-path) --no-config -c '
    source "$argv[1]"; or exit 1
    if test "$argv[2]" = bf16
        __dgx_tunnel __dgx_verify_forward 11434; or exit 1
        __dgx_version >/dev/null; or exit $status
        __dgx_tag "$argv[3]"; or exit $status
    else
        __dgx_tunnel __dgx_verify_forward 18432; or exit 1
    end
    exec codex $argv[4..]
' (status filename) "$mode" "$argv[1]" $argv[2..]
end

function __dgx_codex --argument-names mode tag effort
    set -e argv[1..3]
    if set -q CODEX_EXEC_SERVER_URL; or not __dgx_check_args "$mode" $argv
        echo '接続先・モデル・権限の上書きはできません。通常の codex を使用してください。' >&2
        return 2
    end
    set -lx NO_PROXY "127.0.0.1,localhost,$NO_PROXY"
    set -lx no_proxy "127.0.0.1,localhost,$no_proxy"
    set -l args -m "$tag" --sandbox workspace-write --ask-for-approval on-request -c 'approvals_reviewer="user"'
    if test -n "$effort"
        set -a args -c "model_reasoning_effort=\"$effort\""
    end
    if test "$mode" = nvfp4
        set -a args --no-daemon -c 'model_provider="dgx_muse"' \
            -c 'model_providers.dgx_muse={name="DGX Muse",base_url="http://127.0.0.1:18432/v1",wire_api="responses",requires_openai_auth=false}' \
            -c 'web_search="disabled"'
        __dgx_locked __dgx_connect 18432
        or return $status
        __dgx_tunnel __dgx_managed 18432 "$mode" "$tag" $args $argv
        return $status
    end

    set -lx OLLAMA_HOST http://127.0.0.1:11434
    set -lx CODEX_OSS_BASE_URL "$OLLAMA_HOST/v1"
    set -lx CODEX_OSS_PORT 11434
    set args --oss --local-provider ollama $args
    if test "$mode" = bf16
        __dgx_locked __dgx_connect 11434
        or return $status
        __dgx_tunnel __dgx_managed 11434 "$mode" "$tag" $args $argv
    else
        dgx-connect >/dev/null
        or return $status
        if test "$mode" = int4
            __dgx_tunnel __dgx_check_int4 11434
            or return $status
        end
        __dgx_tag "$tag"
        or return $status
        command codex $args $argv
    end
end

function codex-muse
    set -l usage 'codex-muse [--bf16 | --nvfp4] [--xhigh] [CODEX_ARGS...] [--] [PROMPT]'
    set -l effort high
    set -l mode int4
    set -l tag muse-glimmer-1.5:30b
    while set -q argv[1]
        switch "$argv[1]"
            case -h --help
                printf '%s\n' "$usage" '' \
                    'Run Codex locally with Muse Glimmer 1.5 on DGX Spark.' \
                    'The default is INT4 via Ollama with high reasoning effort.' '' \
                    '  --bf16      Use BF16 via Ollama.' \
                    '  --nvfp4     Use NVFP4 via vLLM with DFlash-2. Startup can take minutes.' \
                    '  --xhigh     Set reasoning effort to xhigh for any Muse model.' \
                    '  --          Pass a prompt that starts with a dash.' \
                    '  -h, --help  Show this help without connecting to the DGX.' '' \
                    'Place Muse options before Codex arguments. Run codex --help for CLI options.' '' \
                    Examples \
                    '  codex-muse --nvfp4 --xhigh "Explain the changes"' \
                    '  codex-muse -- "--help should list all options"' '' \
                    'Before switching between BF16 and NVFP4, close all sessions using the' \
                    'current model, then run dgx-muse-stop --bf16 or dgx-muse-stop --nvfp4.'
                return 0
            case --xhigh
                if test "$effort" = high
                    set effort xhigh
                    set -e argv[1]
                    continue
                end
            case --bf16 --nvfp4
                if test "$mode" = int4
                    set mode (string sub -s 3 -- "$argv[1]")
                    set tag glimmer
                    test "$mode" != bf16; or set tag muse-glimmer-1.5:30b-gguf-bf16
                    set -e argv[1]
                    continue
                end
            case '*'
                break
        end
        echo "$usage" >&2
        return 2
    end
    __dgx_codex "$mode" "$tag" "$effort" $argv
end

function codex-flint
    __dgx_codex flint flint-1.1:40b-a2b-q4_K_M '' $argv
end
