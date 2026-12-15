// Closed-loop software plant. The controller library receives only sensed inputs.
use controller::Controller;
include!(env!("SCENARIO"));

fn main() {
    let mut controller = Controller::new();
    let mut v = INITIAL;
    let mut tick = 0;
    let mut output = 0;
    println!("ns,command_v,reference_v,voltage_v,action_v_per_s,sampled,updated");
    loop {
        let command = if tick < STEP_NS { 0. } else { COMMAND };
        let result = controller.advance(tick, command, v).unwrap();
        println!(
            "{tick},{command:.17e},{:.17e},{v:.17e},{:.17e},{},{}",
            result.reference_v, result.action_v_per_s, result.sampled as u8, result.updated as u8,
        );
        if tick == STOP_NS {
            break;
        }
        if output == tick {
            output += OUTPUT_NS;
        }
        let mut next = controller.deadline_ns().min(output);
        if STEP_NS > tick {
            next = next.min(STEP_NS);
        }
        assert!(next > tick && next <= STOP_NS);
        v += (next - tick) as f64 * 1e-9 * result.action_v_per_s;
        tick = next;
    }
}
