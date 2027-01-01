function combined
fprintf('MATLAB %s %s\n',version,computer);
for name = {'numeric','rf','feedback'}
    try
        switch name{1}
        case 'numeric'
            numericStudy();
        case 'rf'
            rf_reference('rf.csv');
        case 'feedback'
            simulink_reference('simulink.csv');
        end
        fprintf('COLLECTED %s\n',name{1});
    catch err
        fprintf('PENDING %s %s\n%s\n',name{1},err.identifier,getReport(err,'basic','hyperlinks','off'));
    end
end
end
function numericStudy
diary('matlab.txt')
guardDiary=onCleanup(@()diary('off'));
matlab_reference
end
