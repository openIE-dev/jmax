# Largest fraction of all-or-none burst pairs at 99% decode.
p = 0.8;
independent = 77760/78125;
burst = 1-(1-p)^2;
limit = (independent-0.99)/(independent-burst);
