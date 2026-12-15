#![no_std]
#![forbid(unsafe_code)]
// Generated from a JMax sampled voltage loop. All inputs and outputs use SI.
// The caller owns the clock and any I/O. A rejected update leaves state intact.
pub const SAMPLE_NS: u64 = 300000000;
pub const CONTROL_NS: u64 = 200000000;
pub const GAIN_HZ: f64 = 8.00000000000000044e-1;
pub const FIRST_SAMPLE_NS: u64 = 40000000;
pub const FIRST_CONTROL_NS: u64 = 0;

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Controller {
    next_sample: u64,
    next_control: u64,
    last: Option<u64>,
    reference: f64,
    action: f64,
}

#[derive(Debug, PartialEq)]
pub enum Fault {
    NonFinite,
    MissedTick,
    OutOfOrder,
    ClockOverflow,
}

#[derive(Clone, Copy, Debug)]
pub struct Output {
    pub sampled: bool,
    pub updated: bool,
    pub reference_v: f64,
    pub action_v_per_s: f64,
}

impl Controller {
    pub const fn new() -> Self {
        Self {
            next_sample: FIRST_SAMPLE_NS,
            next_control: FIRST_CONTROL_NS,
            last: None,
            reference: 0.00000000000000000e+0,
            action: 0.00000000000000000e+0,
        }
    }

    pub fn deadline_ns(&self) -> u64 {
        self.next_sample.min(self.next_control)
    }

    pub fn advance(&mut self, ns: u64, command_v: f64, voltage_v: f64) -> Result<Output, Fault> {
        if !command_v.is_finite() || !voltage_v.is_finite() {
            return Err(Fault::NonFinite);
        }
        if self.last.is_some_and(|t| ns <= t) {
            return Err(Fault::OutOfOrder);
        }
        if ns > self.deadline_ns() {
            return Err(Fault::MissedTick);
        }
        let mut next = *self;
        let sampled = ns == self.next_sample;
        let updated = ns == self.next_control;
        if sampled {
            next.reference = command_v;
            next.next_sample = ns.checked_add(SAMPLE_NS).ok_or(Fault::ClockOverflow)?;
        }
        // Both clocks read the same pre-update snapshot, even on coincident ticks.
        if updated {
            next.action = GAIN_HZ * (self.reference - voltage_v);
            if !next.action.is_finite() {
                return Err(Fault::NonFinite);
            }
            next.next_control = ns.checked_add(CONTROL_NS).ok_or(Fault::ClockOverflow)?;
        }
        next.last = Some(ns);
        *self = next;
        Ok(Output {
            sampled,
            updated,
            reference_v: self.reference,
            action_v_per_s: self.action,
        })
    }
}

impl Default for Controller {
    fn default() -> Self {
        Self::new()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn errors_are_atomic() {
        let mut c = Controller::new();
        let start = c;
        assert_eq!(c.advance(0, f64::NAN, 1.).unwrap_err(), Fault::NonFinite);
        assert_eq!(c.advance(c.deadline_ns() + 1, 2., 1.).unwrap_err(), Fault::MissedTick);
        assert_eq!(c, start);
        c.advance(0, 0., 0.).unwrap();
        let ok = c;
        assert_eq!(c.advance(0, 1., 0.).unwrap_err(), Fault::OutOfOrder);
        assert_eq!(c, ok);
        c.next_sample = u64::MAX;
        c.next_control = u64::MAX;
        let before = c;
        assert_eq!(c.advance(u64::MAX, 0., 0.).unwrap_err(), Fault::ClockOverflow);
        assert_eq!(c, before);
    }

    #[test]
    fn coincident_clocks_use_old_reference() {
        let mut c = Controller::new();
        c.next_sample = 0;
        c.next_control = 0;
        c.reference = 1.;
        let out = c.advance(0, 3., 1.).unwrap();
        assert_eq!(out.action_v_per_s, 0.);
        assert_eq!(out.reference_v, 3.);
        assert!(out.updated && out.sampled);
    }
}
