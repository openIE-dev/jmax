fprintf('GNU Octave %s\n',version());
a=[1,2,3,4];
b=a;
c=a(2:4);
b(2)=9;
c(2)=7;
fprintf('copies %s\n',strjoin(arrayfun(@num2str,[a,b,c],'UniformOutput',false),','));
a=[1,9,7,4];
a([1,1,4])=[10,20,30];
fprintf('repeated %s\n',strjoin(arrayfun(@num2str,a,'UniformOutput',false),','));
a(2:4)=a(1:3);
fprintf('overlap %s\n',strjoin(arrayfun(@num2str,a,'UniformOutput',false),','));
a=[1,2,3];
seen=[];
for x=a
  seen(end+1)=x;
  if x==1
    a(2)=8;
  end
end
fprintf('snapshot %s\n',strjoin(arrayfun(@num2str,[seen,a],'UniformOutput',false),','));
