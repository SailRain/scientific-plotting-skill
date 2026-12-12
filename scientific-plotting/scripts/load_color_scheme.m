function scheme = load_color_scheme(scheme_id)
%LOAD_COLOR_SCHEME Load a shared plotting color scheme from bundled JSON.
%   SCHEME = LOAD_COLOR_SCHEME() loads the default SailRain scheme.
%   SCHEME = LOAD_COLOR_SCHEME(NAME) selects an exact ID or a display name
%   from LIST_COLOR_SCHEMES. Display names are matched without regard to case.
%   Files are located relative to this function, not the working directory.
%   SCHEME contains id, display_name, author, source_note and its supported
%   color tables. Optional categorical_source_labels
%   record provenance only and do not assign meanings to other datasets.
%   Schemes with named palettes expose named_palettes, palette_groups, and
%   palette_defaults. Use SELECT_PALETTE to select colors by role and count.
%   Optional sequential_colors and diverging_colors supply ordered RGB
%   stops for 2D Color Maps. The middle diverging stop marks the reference.
%   Colors are finite, real RGB values between 0 and 1. Task scripts select
%   colors and pass explicit RGB values to the plotting functions; this
%   loader does not allocate, interpolate, or cycle colors.
%   MATLAB R2020a or later is the compatibility target.

if nargin < 1
    scheme_id = 'sailrain';
end
if ~is_text_row(scheme_id)
    error('ColorScheme:InvalidId', ...
        'The color scheme identifier must be a nonempty character row or string scalar.');
end
scheme_id = strtrim(char(scheme_id));
if isempty(scheme_id)
    error('ColorScheme:InvalidId','Supply a scheme ID or display name.');
end
skill_root = fileparts(fileparts(mfilename('fullpath')));
directory = fullfile(skill_root,'assets','color-schemes');
if isempty(regexp(scheme_id,'^[a-z][a-z0-9_-]*$','once')) || ~isfile(fullfile(directory,[scheme_id '.json']))
    catalog = list_color_schemes();
    matches = strcmpi(scheme_id,strtrim({catalog.display_name}));
    if ~any(matches)
        if contains(scheme_id,{'/',char(92)}) || any(scheme_id < ' ') || endsWith(scheme_id,'.json','IgnoreCase',true)
            error('ColorScheme:InvalidId','Supply a scheme ID or display name.');
        end
        error('ColorScheme:UnknownScheme','Unknown color scheme: %s. Use list_color_schemes to see available names.',scheme_id);
    elseif nnz(matches) > 1
        error('ColorScheme:AmbiguousName','Display name %s matches multiple schemes. Select an exact ID: %s.', ...
            scheme_id,strjoin({catalog(matches).id},', '));
    end
    scheme_id = catalog(matches).id;
end
scheme = read_color_scheme_file(fullfile(directory,[scheme_id '.json']),scheme_id);

if any(isfield(scheme,{'named_palettes','palette_groups','palette_defaults'}))
    if ~all(isfield(scheme,{'named_palettes','palette_groups'}))
        error('ColorScheme:InvalidScheme','Named palettes require named_palettes and palette_groups.');
    end
    scheme = resolve_named_palettes(scheme);
end
color_fields = {'categorical_colors', 'waveform_colors', 'phase_trajectory_color'};
if ~any(isfield(scheme,[color_fields,{'named_palettes','sequential_colors','diverging_colors'}]))
    error('ColorScheme:InvalidColors','Supply at least one usable color table.');
end
for k = 1:numel(color_fields)
    field = color_fields{k};
    if ~isfield(scheme,field), continue; end
    if isnumeric(scheme.(field)) && ...
            isvector(scheme.(field)) && numel(scheme.(field)) == 3
        % JSON numeric vectors decode as columns; return one RGB row.
        scheme.(field) = reshape(scheme.(field), 1, 3);
    end
    if ~is_rgb_table(scheme.(field))
        error('ColorScheme:InvalidColors', ...
            '%s must be a nonempty N-by-3 table of finite, real RGB values between 0 and 1.', field);
    end
    scheme.(field) = double(scheme.(field));
end
if isfield(scheme,'phase_trajectory_color') && size(scheme.phase_trajectory_color, 1) ~= 1
    error('ColorScheme:InvalidColors', 'phase_trajectory_color must contain exactly one RGB row.');
end

ramps = {'sequential_colors', 'diverging_colors'};
for k = 1:numel(ramps)
    name = ramps{k};
    if isfield(scheme, name)
        stops = scheme.(name);
        if ~is_rgb_table(stops) || size(stops, 1) < 2
            error('ColorScheme:InvalidColors', '%s requires at least two valid RGB rows.', name);
        end
        if strcmp(name, 'diverging_colors') && mod(size(stops, 1), 2) == 0
            error('ColorScheme:InvalidColors', 'diverging_colors requires an odd number of RGB rows with a central reference color.');
        end
        scheme.(name) = double(stops);
    end
end

if isfield(scheme, 'categorical_source_labels')
    labels = scheme.categorical_source_labels;
    if isstring(labels)
        labels = cellstr(labels);
    end
    if ~(isfield(scheme,'categorical_colors') && iscell(labels) && isvector(labels) && ...
            numel(labels) == size(scheme.categorical_colors, 1))
        error('ColorScheme:InvalidScheme', ...
            'categorical_source_labels must contain one text label per categorical color.');
    end
    for k = 1:numel(labels)
        if ~is_text_row(labels{k})
            error('ColorScheme:InvalidScheme', ...
                'Each categorical_source_labels entry must be nonempty text.');
        end
        labels{k} = char(labels{k});
    end
    scheme.categorical_source_labels = reshape(labels, 1, []);
end
end

function scheme = resolve_named_palettes(scheme)
if any(isfield(scheme, {'categorical_colors','waveform_colors','phase_trajectory_color'}))
    error('ColorScheme:InvalidScheme','Use palette defaults to define the standard color fields in a named scheme.');
end
palettes = scheme.named_palettes;
groups = scheme.palette_groups;
defaults = struct();
if isfield(scheme,'palette_defaults'), defaults = scheme.palette_defaults; end
if ~isstruct(palettes) || ~isscalar(palettes) || isempty(fieldnames(palettes)) || ...
        ~isstruct(groups) || ~isscalar(groups) || ~isstruct(defaults) || ~isscalar(defaults)
    error('ColorScheme:InvalidScheme', 'Supply named palettes, groups, and defaults as JSON objects.');
end
names = fieldnames(palettes);
for k = 1:numel(names)
    name = names{k};
    if isempty(regexp(name,'^[a-z][a-z0-9_]*$','once'))
        error('ColorScheme:InvalidScheme','Invalid palette name: %s.',name);
    end
    rows = palettes.(name);
    if isnumeric(rows) && isvector(rows) && numel(rows) == 3
        rows = reshape(rows,1,3);
    end
    if ~is_rgb_table(rows)
        error('ColorScheme:InvalidColors','Palette %s must contain valid RGB rows.',name);
    end
    palettes.(name) = double(rows);
end
group_names = fieldnames(groups);
if ~all(ismember(group_names,{'series','categories','objects'}))
    error('ColorScheme:InvalidScheme','Unknown palette group.');
end
assigned = {};
for k = 1:numel(group_names)
    name = group_names{k};
    if ~iscellstr(groups.(name)) || ~isvector(groups.(name)) || ...
            isempty(groups.(name)) || ~all(ismember(groups.(name),names)) || ...
            numel(unique(groups.(name))) ~= numel(groups.(name))
        error('ColorScheme:InvalidScheme','Group %s requires a list of distinct named palettes.',name);
    end
    groups.(name) = reshape(groups.(name),1,[]);
    assigned = [assigned,groups.(name)]; %#ok<AGROW>
end
if ~all(ismember(names,assigned))
    error('ColorScheme:InvalidScheme','Assign every named palette to a palette group.');
end
legacy = any(isfield(defaults,{'series_pair','series_triple'}));
keys = fieldnames(defaults);
if legacy
    old_keys = {'series_pair','series_triple','phase','flat_categories','slice_categories'};
    if ~isempty(setxor(keys,old_keys))
        error('ColorScheme:InvalidScheme','A legacy pair/triple definition requires all legacy default roles.');
    end
elseif ~all(ismember(keys,{'series','phase','flat_categories','slice_categories'}))
    error('ColorScheme:InvalidScheme','Unknown palette default role.');
end
for k = 1:numel(keys)
    name = keys{k};
    group = 'series';
    if endsWith(name,'categories'), group = 'categories'; end
    value = defaults.(name);
    if is_text_row(value)
        candidates = {value};
    elseif ~legacy && strcmp(group,'series') && iscellstr(value) && isvector(value) && ~isempty(value)
        candidates = reshape(value,1,[]);
        defaults.(name) = candidates;
    else
        error('ColorScheme:InvalidScheme','Invalid default for %s.',name);
    end
    if ~isfield(groups,group) || ~all(ismember(candidates,groups.(group))) || ...
            numel(unique(candidates)) ~= numel(candidates)
        error('ColorScheme:InvalidScheme','Default %s requires distinct palette names from group %s.',name,group);
    end
    % Preserve direct access to the first default table in supported roles.
    first = palettes.(candidates{1});
    switch name
        case {'series','series_pair'}
            scheme.waveform_colors = first;
        case 'phase'
            scheme.phase_trajectory_color = first(1,:);
        case 'flat_categories'
            scheme.categorical_colors = first;
    end
end
if legacy && (size(palettes.(defaults.series_pair),1) < 2 || size(palettes.(defaults.series_triple),1) < 3)
    error('ColorScheme:InvalidScheme','Series pair and triple defaults require at least two and three colors respectively.');
end
scheme.named_palettes = palettes;
scheme.palette_groups = groups;
if isfield(scheme,'palette_defaults'), scheme.palette_defaults = defaults; end
end

function valid = is_text_row(value)
valid = (ischar(value) && isrow(value) && ~isempty(value)) || ...
    (isstring(value) && isscalar(value) && ~ismissing(value) && strlength(value) > 0);
end

function valid = is_rgb_table(value)
valid = isnumeric(value) && isreal(value) && ismatrix(value) && ...
    ~isempty(value) && size(value, 2) == 3 && ...
    all(isfinite(value(:))) && all(value(:) >= 0 & value(:) <= 1);
end
