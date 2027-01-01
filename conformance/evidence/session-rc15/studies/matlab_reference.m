
disp(version)
a=diag([4,9]); v=[3,1,2]; i=1:3; d=[10,5,10]; z=3+4i; g=(50-50)/(50+50);
m=reshape(1:4,2,2); h=[1,2;3,4]; w=[9,4,8]; x=3; u=5;
choose=@(n) 3*(n<2)+9*(n>=2); assert(3>2); checked=4; sq=@(x) x*x;
total=0; for j=1:4, total=total+j; end
name="abs";
try
 y=abs(0.4); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="accuracy";
try
 y=mean([1,0]==[1,0]); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="acos";
try
 y=acos(0.4); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="asin";
try
 y=asin(0.4); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="atan2";
try
 y=atan2(1,0); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="blackman";
try
 y=blackman(3); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="ceil";
try
 y=ceil(0.4); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="chol";
try
 y=chol(a,'lower'); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="cholesky";
try
 y=chol(a,'lower'); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="clamp";
try
 y=min(max(8,1),4); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="cond";
try
 y=cond(a); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="convolve";
try
 y=conv([1,2,3],[1,-1]); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="copy";
try
 y=v; fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="corr";
try
 y=corr(i(:),i(:)); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="correlation";
try
 y=corr(i(:),i(:)); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="cos";
try
 y=cos(0.4); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="cov";
try
 y=cov(i); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="covariance";
try
 y=cov(i); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="cross";
try
 y=cross([1,0,0],[0,1,0]); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="cumsum";
try
 y=cumsum(v); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="det";
try
 y=det(a); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="diff";
try
 y=diff(v); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="dot";
try
 y=dot([1,2],[2,3]); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="erf";
try
 y=erf(2); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="erfc";
try
 y=erfc(2); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="exp";
try
 y=exp(0.4); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="eye";
try
 y=eye(2); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="factorial";
try
 y=factorial(2); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="fft";
try
 y=abs(fft([1,0,0,0])); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="fir_filter";
try
 y=filter([1,0],1,[1,2,3]); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="flatten";
try
 y=m(:); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="floor";
try
 y=floor(0.4); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="gamma";
try
 y=gamma(2); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="gelu";
try
 y=0.0*(1+erf(0.0/sqrt(2)))/2; fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="hamming";
try
 y=hamming(3); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="hann";
try
 y=hann(3); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="identity";
try
 y=eye(2); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="imag";
try
 y=imag(z); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="inv";
try
 y=inv(a); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="inverse";
try
 y=inv(a); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="len";
try
 y=length(v); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="lgamma";
try
 y=gammaln(2); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="linspace";
try
 y=linspace(0,2,3); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="ln";
try
 y=log(2); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="ln_gamma";
try
 y=gammaln(2); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="log";
try
 y=log(0.4); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="log10";
try
 y=log10(0.4); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="log2";
try
 y=log2(0.4); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="mask";
try
 y=i([true,false,true]); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="matmul";
try
 y=a*a; fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="max";
try
 y=max(v); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="max_drawdown";
try
 y=max(1-d./cummax(d)); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="mean";
try
 y=mean(v); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="median";
try
 y=median(v); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="min";
try
 y=min(v); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="mse_loss";
try
 y=mean(([1,2]-[0,1]).^2); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="ndims";
try
 y=ndims(m); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="norm";
try
 y=norm([3,4]); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="normal_cdf";
try
 y=0.5*erfc(-0.0/sqrt(2)); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="normal_pdf";
try
 y=exp(-0.0^2/2)/sqrt(2*pi); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="npv";
try
 y=sum((1:3)./((1+0).^(1:3))); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="ones";
try
 y=ones(2,2); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="pearson";
try
 y=corr(i(:),i(:)); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="percentile";
try
 y=quantile(i,0.5); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="phase";
try
 y=angle(z); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="pinv";
try
 y=pinv(a); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="polyval";
try
 y=polyval([1,2,1],2); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="pow";
try
 y=2^3; fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="prod";
try
 y=prod(v); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="rank";
try
 y=rank(a); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="real";
try
 y=real(z); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="relu";
try
 y=max(0,0.0); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="round";
try
 y=round(0.4); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="shape";
try
 y=size(m); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="sigmoid";
try
 y=1/(1+exp(-0.0)); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="sin";
try
 y=sin(0.4); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="size";
try
 y=length(v); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="sma";
try
 y=conv(1:3,[.5,.5],'valid'); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="smith_gamma";
try
 y=[real(g),imag(g)]; fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="smith_sphere";
try
 y=[2*real(g),2*imag(g),1-abs(g)^2]/(1+abs(g)^2); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="softmax";
try
 y=exp([0,0])/sum(exp([0,0])); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="solve";
try
 y=a\[8;27]; fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="sort";
try
 y=sort(v); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="spmv";
try
 y=sparse(diag([2,4]))*[3;5]; fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="spsolve";
try
 y=sparse(diag([2,4]))\[6;20]; fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="sqrt";
try
 y=sqrt(0.4); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="std";
try
 y=std(v); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="sum";
try
 y=sum(v); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="svd";
try
 y=svd(a); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="swish";
try
 y=0.0/(1+exp(-0.0)); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="syntax/assert";
try
 y=checked; fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="syntax/compound";
try
 y=u+4; fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="syntax/comprehension";
try
 y=i.^2; fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="syntax/conditional";
try
 y=choose(1); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="syntax/fn";
try
 y=sq(3); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="syntax/for";
try
 y=total; fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="syntax/index";
try
 y=w(1); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="syntax/let";
try
 y=x+4; fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="syntax/matrix multiply";
try
 y=h*eye(2); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="syntax/plot value";
try
 y=sum(i); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="syntax/power";
try
 y=2^3; fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="syntax/power alias";
try
 y=2^3; fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="syntax/reduction";
try
 y=sum(i.^2); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="syntax/slice";
try
 y=w(2:end); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="syntax/transpose operator";
try
 y=h'; fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="tan";
try
 y=tan(0.4); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="tanh_act";
try
 y=tanh(0.0); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="to_matrix";
try
 y=m; fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="tr";
try
 y=trace(a); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="trace";
try
 y=trace(a); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="transpose";
try
 y=transpose(a); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="unique";
try
 y=unique([1,1,2]); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="var";
try
 y=var(v); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="variance";
try
 y=var(v); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end
name="zeros";
try
 y=zeros(2,2); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
catch err
 fprintf(2,'UNAVAILABLE %s %s\n',name,err.identifier);
end

tt=[4;2;2;6]; ee=[1;0;1;0]; times=unique(tt);
risk=arrayfun(@(t) sum(tt>=t),times);
events=arrayfun(@(t) sum(tt==t & ee==1),times);
lost=arrayfun(@(t) sum(tt==t & ee==0),times);
km=cumprod(1-events./risk);

try
 [surv,at]=ecdf(tt,'Censoring',1-ee,'Function','survivor');
 ks=arrayfun(@(t) surv(find(at<=t,1,'last')),times);
 assert(max(abs(ks-km))<1e-12)
 km=ks;
 fprintf(2,'MATLAB ecdf verified\n');
catch err
 fprintf(2,'MATLAB ecdf unavailable or inconsistent %s\n',err.identifier);
end
name="km_curve"; y=[times,risk,events,lost,km]; fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
name="km_survival"; y=km(2); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
name="km_rmst"; y=sum(diff([0;times]).*[1;km(1:end-1)]); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
name="km_quantile"; y=times(find(km<=.5,1)); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
name="km_stderr"; y=km(2)*sqrt(sum(events(1:2)./(risk(1:2).*(risk(1:2)-events(1:2))))); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
name="km_before"; y=prod(1-events(times<2)./risk(times<2)); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
name="km_after"; y=sum(diff([0;2;4;8]).*cumprod([1;1-1/2;1-1/1])); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
name="km_open"; y=prod(1-[0,0]./[2,1]); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
name="km_zero"; y=prod(1-[2]./[3]); fprintf('%s\t%d %d',name,size(y,1),size(y,2)); fprintf(' %.17g',full(y(:))); fprintf('\n');
