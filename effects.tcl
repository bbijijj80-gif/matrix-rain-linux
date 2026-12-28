# A burst lives on the canvas independently of the rain animation.
namespace eval sparks {
    variable serial 0
    proc burst {canvas glyph color count} {
        variable serial
        set tag spark[incr serial]
        set x [expr {rand() * [winfo width $canvas]}]
        set y [expr {rand() * [winfo height $canvas]}]
        for {set i 0} {$i < $count} {incr i} {
            set angle [expr {6.283185 * $i / $count}]
            set item [$canvas create text $x $y -text $glyph -fill $color -tags $tag -font {Courier 15 bold}]
            fly $canvas $item [expr {5*cos($angle)}] [expr {5*sin($angle)}] 12
        }
    }
    proc fly {canvas item dx dy life} {
        if {![winfo exists $canvas]} {return}
        if {$life == 0} {
            $canvas delete $item
            return
        }
        $canvas move $item $dx $dy
        after 32 [list sparks::fly $canvas $item $dx [expr {$dy+0.22}] [expr {$life-1}]]
    }
}
