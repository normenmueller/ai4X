function __ai4x_candidates
    set -l args (commandline -opc)[2..]
    set -l cur (commandline -ct)
    for choice in (command ai4x --complete (count $args) $args)
        if test "$choice" = :directory
            if not string match -q -- '-*' "$cur"; or contains -- -- $args
                __fish_complete_directories "$cur"
            end
        else
            echo $choice
        end
    end
end

complete -c ai4x -f -a '(__ai4x_candidates)'
