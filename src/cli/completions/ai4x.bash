# Use Readline's filename quoting, including on macOS Bash 3.2.
_ai4x() {
    local cur=${COMP_WORDS[COMP_CWORD]} choice dir
    local -a args=("${COMP_WORDS[@]:1:COMP_CWORD-1}")
    COMPREPLY=()
    while IFS= read -r choice; do
        if [[ $choice == :directory ]]; then
            if [[ $cur == -* && ${args[*]} != *" --" ]]; then continue; fi
            while IFS= read -r dir; do
                COMPREPLY+=("$dir")
            done < <(compgen -d -- "$cur")
        elif [[ $choice == "$cur"* ]]; then
            COMPREPLY+=("$choice")
        fi
    done < <(command ai4x --complete "$((COMP_CWORD - 1))" "${args[@]}" "${COMP_WORDS[@]:COMP_CWORD+1}")
}
complete -o filenames -F _ai4x ai4x
