function colors = select_palette(scheme, role, count, palette)
%SELECT_PALETTE Return scheme colors for a plotting role in palette order.
%   COLORS = SELECT_PALETTE(SCHEME, ROLE) returns the complete default table.
%   SCHEME is the result of LOAD_COLOR_SCHEME. ROLE is series, phase,
%   flat_categories, slice_categories, or objects. An optional positive
%   COUNT returns that many rows. For ordered series or phase defaults,
%   the first palette with enough rows is selected. PALETTE selects by name
%   within the role's group and is required for objects. Use [] for COUNT
%   to obtain the entire named palette before choosing specific rows.
if nargin < 3, count = []; end
if nargin < 4, palette = ''; end
if ~(isempty(count) || (isnumeric(count) && isreal(count) && isscalar(count) && ...
        isfinite(count) && count >= 1 && count == fix(count)))
    error('ColorScheme:InvalidCount','The requested color count must be a positive integer.');
end
if ~(ischar(role) && isrow(role) || isstring(role) && isscalar(role) && ~ismissing(role))
    error('ColorScheme:InvalidRole','Supply one plot role.');
end
role = char(role);
switch role
    case {'series','phase'}
        group = 'series';
    case {'flat_categories','slice_categories'}
        group = 'categories';
    case 'objects'
        group = 'objects';
    otherwise
        error('ColorScheme:InvalidRole','Unknown palette role: %s.',role);
end
if ~(isempty(palette) || (ischar(palette) && isrow(palette)) || ...
        (isstring(palette) && isscalar(palette) && ~ismissing(palette)))
    error('ColorScheme:InvalidPalette','Supply one palette name.');
end
palette = char(palette);
if ~isempty(palette)
    if ~isfield(scheme,'named_palettes') || ~isfield(scheme.palette_groups,group) || ...
            ~ismember(palette,scheme.palette_groups.(group))
        error('ColorScheme:InvalidPalette','Palette %s is unavailable for role %s.',palette,role);
    end
    colors = scheme.named_palettes.(palette);
elseif strcmp(role,'objects')
    error('ColorScheme:InvalidPalette','Select an explicit named palette for objects.');
elseif isfield(scheme,'named_palettes')
    key = role;
    if ~isfield(scheme,'palette_defaults'), missing_role(scheme,role); end
    defaults = scheme.palette_defaults;
    if isfield(defaults,'series_pair') && strcmp(group,'series')
        % Older definitions selected a different table beginning at three.
        if ~isempty(count) && count >= 3
            key = 'series_triple';
        elseif strcmp(role,'series')
            key = 'series_pair';
        end
    end
    if ~isfield(defaults,key), missing_role(scheme,role); end
    candidates = cellstr(defaults.(key));
    capacities = cellfun(@(id) size(scheme.named_palettes.(id),1),candidates);
    index = 1;
    if ~isempty(count)
        index = find(capacities>=count,1);
        if isempty(index)
            error('ColorScheme:InsufficientColors','The default %s palettes for %s supply at most %d colors; %d requested.', ...
                role,scheme.id,max(capacities),count);
        end
    end
    colors = scheme.named_palettes.(candidates{index});
else
    switch role
        case 'series'
            key = 'waveform_colors';
        case 'phase'
            key = 'phase_trajectory_color';
        otherwise
            key = 'categorical_colors';
    end
    if ~isfield(scheme,key), missing_role(scheme,role); end
    colors = scheme.(key);
end
if ~isempty(count)
    if count > size(colors,1)
        error('ColorScheme:InsufficientColors','The selected palette has %d rows for %d identities.',size(colors,1),count);
    end
    colors = colors(1:count,:);
end
end

function missing_role(scheme,role)
error('ColorScheme:MissingPalette','Color scheme %s has no default for %s. Supply explicit colors or select a palette for this role.', ...
    scheme.id,role);
end
