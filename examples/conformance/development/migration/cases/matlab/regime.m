% One offer in five has all-or-none reception within each burst.
p = 0.8;
r = 0.2;
lost = 1 - p;
miss = lost^7 + 7*p*lost^6 + 21*p^2*lost^5;
decoded = (1-r)*(1-miss) + r*(1-lost^2);
