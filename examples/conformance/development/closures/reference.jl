# Snapshot capture via let makes the intended binding time explicit.
calibrate(gain, offset) = sample -> gain*sample + offset
function trials()
    for i in -16:16
        west = calibrate(i/8, -0.5)
        east = calibrate(-i/8, 0.5)
        gain = i/8
        frozen = let gain = gain
            x -> gain*x
        end
        gain += 9.0
        for j in -4:4
            x = j/2
            println(join([i,j,west(x),east(x),frozen(x)], ','))
        end
    end
end
println(stderr,"Julia ",VERSION)
trials()
