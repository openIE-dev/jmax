function simulink_reference(destination)
% Independent R02 reference. Run from a licensed MATLAB + Simulink session.
if nargin < 1
    destination = 'simulink.csv';
end
destination = char(destination);
metadata = [destination '.txt'];
if isfile(destination) || isfile(metadata)
    error('Choose a fresh output path. Existing files are preserved.')
end
load_system('simulink')
[~, model] = fileparts(tempname);
new_system(model)
cleanup = onCleanup(@() close_system(model,0));
set_param(model,'SolverType','Fixed-step','Solver','ode4','FixedStep','0.01', ...
    'StopTime','2.4','EnableMultiTasking','off','ReturnWorkspaceOutputs','on')
add_block('simulink/Sources/Step',[model '/Command'], ...
    'Time','0.37','Before','0','After','3','SampleTime','0')
add_block('simulink/Discrete/Zero-Order Hold',[model '/Reference'], ...
    'SampleTime','[0.30 0.04]')
add_block('simulink/Math Operations/Sum',[model '/Error'],'Inputs','+-')
add_block('simulink/Math Operations/Gain',[model '/Rate'],'Gain','0.8')
add_block('simulink/Discrete/Zero-Order Hold',[model '/Control'],'SampleTime','0.2')
add_block('simulink/Continuous/Integrator',[model '/Store'],'InitialCondition','2')
add_block('simulink/Sinks/To Workspace',[model '/Voltage'], ...
    'VariableName','xLog','SaveFormat','Timeseries','SampleTime','0.01')
add_block('simulink/Sinks/To Workspace',[model '/Action'], ...
    'VariableName','uLog','SaveFormat','Timeseries','SampleTime','0.01')
add_line(model,'Command/1','Reference/1')
add_line(model,'Reference/1','Error/1')
add_line(model,'Store/1','Error/2')
add_line(model,'Error/1','Rate/1')
add_line(model,'Rate/1','Control/1')
add_line(model,'Control/1','Store/1')
add_line(model,'Store/1','Voltage/1')
add_line(model,'Control/1','Action/1')
result = sim(model);
t = (0:240)'/100;
for log = {result.xLog, result.uLog}
    ts = log{1};
    assert(numel(ts.Time)==241 && all(abs(ts.Time(:)-t)<1e-10) && ...
        numel(ts.Data)==241 && all(isfinite(ts.Data(:))), 'Invalid output grid')
end
rows = [result.xLog.Time(:),result.xLog.Data(:),result.uLog.Data(:)];
fid = fopen(destination,'wt');
assert(fid>=0,'Could not create reference file')
closeCsv = onCleanup(@() fclose(fid));
fprintf(fid,'time_s,voltage_V,action_V_per_s\n');
fprintf(fid,'%.17g,%.17g,%.17g\n',rows.');
sl = ver('simulink');
mid = fopen(metadata,'wt');
assert(mid>=0,'Could not create provenance record')
closeMeta = onCleanup(@() fclose(mid));
fprintf(mid,'MATLAB %s\nSimulink %s\n%s\n',version,sl.Version,computer);
fprintf(mid,'ode4, single task, 10 ms, 0 to 2.4 s\n');
end
