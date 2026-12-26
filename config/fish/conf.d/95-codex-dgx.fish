# The local SSH config owns the destination and LocalForward.
function __dgx_master_pid
    test -L "$HOME/.ssh/codex-dgx-local.sock"; and return 1
    set -l check (command ssh -S "$HOME/.ssh/codex-dgx-local.sock" -O check spark-ollama-codex 2>&1)
    or return 1
    test (count $check) -gt 0; or return 1
    string match -rg '^Master running \(pid=([0-9]+)\)' -- $check
end

function __dgx_listeners
    command ss -H -ltnp 'sport = :11434'
    or begin
        echo 'ss で 11434 の待受を確認できません。' >&2
        return 1
    end
end

function __dgx_verify_forward
    # A live master alone does not establish who owns the IPv4 listener.
    set -l pid (__dgx_master_pid)
    and set -l listeners (__dgx_listeners)
    and test (count $listeners) -eq 1
    and string match -qr -- " 127\.0\.0\.1:11434[[:space:]].*pid=$pid," "$listeners"
    or begin
        echo '専用 SSH と 127.0.0.1:11434 の待受が一致しません。ss -ltnp で転送元を確認してください。' >&2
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

function dgx-connect
    if not __dgx_master_pid >/dev/null
        set -l sock "$HOME/.ssh/codex-dgx-local.sock"
        set -l listeners (__dgx_listeners)
        or return 1
        if test (count $listeners) -gt 0
            echo '11434 は使用中です。ss -ltnp で確認し、手動転送なら起動した端末で終了してから再試行してください。' >&2
            return 1
        end
        if test -e "$sock"; or test -L "$sock"
            echo "専用ソケットを確認できません。SSH の状態と $sock を確認してください。" >&2
            return 1
        end
        command ssh -4 -fNM -S "$sock" -o ExitOnForwardFailure=yes -o ConnectTimeout=10 spark-ollama-codex
        or begin
            set -l rc $status
            echo 'SSH 転送に失敗しました。接続設定と 11434 の使用状況を確認してください。' >&2
            return $rc
        end
    end
    __dgx_verify_forward
    or return 1
    __dgx_api version '
        if .version | type == "string" and test("^[0-9]+[.][0-9]+[.][0-9]+")
        then "Ollama " + .version else error("invalid version") end'
end

function dgx-disconnect
    if not __dgx_master_pid >/dev/null
        echo '専用の SSH 接続が見つかりません。' >&2
        return 1
    end
    command ssh -S "$HOME/.ssh/codex-dgx-local.sock" -O exit spark-ollama-codex
end

function dgx-models
    dgx-connect >/dev/null
    or return $status
    __dgx_api tags '
        if .models | type == "array" and all(.[]; .name | type == "string" and length > 0 and (test("[[:space:][:cntrl:]]") | not))
        then .models[].name else error("invalid models") end'
end

function dgx-status
    command ssh dgx 'ollama ps && free -h && nvidia-smi'
end

function __dgx_check_args
    # Keep the verified model, local endpoint and interactive approval policy.
    while set -q argv[1]
        set -l arg $argv[1]
        set -e argv[1]
        switch "$arg"
            case --
                break
            case '-m*' '-p*' '-s*' '-a*' --model '--model=*' --profile '--profile=*' \
                '--local-provider*' '--remote*' --cloud --approve-for-me '--approvals-reviewer*' \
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
        string match -qr '^\s*(model|model_providers?|oss_provider|approval_policy|approvals_reviewer|default_permissions|sandbox_mode)\s*[.=]' -- "$arg"
        and return 1
    end
    return 0
end

function __dgx_codex
    set -l tag $argv[1]
    set -e argv[1]
    if set -q CODEX_EXEC_SERVER_URL; or not __dgx_check_args $argv
        echo '接続先・モデル・権限の上書きはできません。通常の codex を使用してください。' >&2
        return 2
    end
    set -l tags (dgx-models)
    or return $status
    if not contains -- "$tag" $tags
        echo "DGX に $tag がありません。dgx-models で確認してください。" >&2
        return 1
    end
    __dgx_verify_forward
    or return 1

    set -lx OLLAMA_HOST http://127.0.0.1:11434
    set -lx CODEX_OSS_BASE_URL "$OLLAMA_HOST/v1"
    set -lx CODEX_OSS_PORT 11434
    set -lx NO_PROXY "127.0.0.1,localhost,$NO_PROXY"
    set -lx no_proxy "127.0.0.1,localhost,$no_proxy"
    command codex --oss --local-provider ollama -m "$tag" --sandbox workspace-write \
        --ask-for-approval on-request -c 'approvals_reviewer="user"' $argv
end

function codex-muse
    set -l effort high
    if test "$argv[1]" = --xhigh
        set effort xhigh
        set -e argv[1]
    end
    __dgx_codex muse-glimmer-1.5:30b -c "model_reasoning_effort=\"$effort\"" $argv
end

function codex-flint
    __dgx_codex flint-1.1:40b-a2b-q4_K_M $argv
end
