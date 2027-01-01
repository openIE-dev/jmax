fprintf('Octave %s\n',version());
m=dlmread('inputs.tsv','\t');
for i=1:rows(m)
    task=m(i,1); n=m(i,3); a=m(i,4); b=m(i,5);
    k=1:n;
    switch task
        case 1
            y=sum(a*sin(k*b))/60;
        case 2
            y=2*mean(sin(k*a).*sin(k*a+b));
        case 3
            y=mean(1-(k*a).^b);
        case 4
            y=sum((k*a-b).^2)/(n-1);
        otherwise
            error('Unknown workload');
    end
    fprintf('%d\t%d\t%.17g\n',task,m(i,2),y);
end
