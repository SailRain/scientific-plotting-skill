function scheme = read_color_scheme_file(filename, id)
%READ_COLOR_SCHEME_FILE Decode one definition and verify its identification.
contents = fileread(filename);
try
    scheme = jsondecode(contents);
catch exception
    error('ColorScheme:InvalidJson','Could not parse %s as JSON: %s',filename,exception.message);
end
if ~(isstruct(scheme) && isscalar(scheme))
    error('ColorScheme:InvalidScheme','Color scheme %s must be a JSON object.',id);
end
for key = {'id','display_name','author','source_note'}
    name = key{1};
    if ~isfield(scheme,name) || ~ischar(scheme.(name)) || ...
            ~isrow(scheme.(name)) || isempty(strtrim(scheme.(name)))
        error('ColorScheme:InvalidScheme','Color scheme %s requires nonempty text in %s.',id,name);
    end
end
if ~strcmp(scheme.id,id)
    error('ColorScheme:InvalidScheme','The color scheme id must match its filename: %s.',id);
end
end
