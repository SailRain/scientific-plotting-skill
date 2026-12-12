function p = prepare_color_map_panel(input, scheme)
%PREPARE_COLOR_MAP_PANEL Map verified values to cell bounds, colors, and labels.
%   Edge fractions are in source array order. SVG fractions increase to the
%   right and downward; colorbar fractions increase from the bottom upward.
if ~(isstruct(input) && isscalar(input))
    error('ColorMap:InvalidPanel', 'Each panel must be a scalar struct.');
end
p.geometry = choice(required(input,'geometry'), 'geometry', {'grid','matrix'});
p.scale = choice(required(input,'scale'), 'scale', {'numeric','categorical'});
values = required(input,'values');
if ~(isnumeric(values) || islogical(values)) || ~isreal(values) || ~ismatrix(values)
    error('ColorMap:InvalidValues', 'values must be a nonempty real numeric matrix.');
end
p.values = exact_double(values, 'values');
p.missing = isnan(p.values);
if present(input,'missing_mask')
    mask = input.missing_mask;
    if ~islogical(mask) || ~isequal(size(mask),size(p.values))
        error('ColorMap:InvalidMask', 'missing_mask must be a logical matrix matching values.');
    end
    p.missing = p.missing | mask;
end
if any(~isfinite(p.values(~p.missing)))
    error('ColorMap:InvalidValues', 'Infinite values must be identified by a verified missing_mask.');
end
p.missing_color = rgb8(option(input,'missing_color',[232 232 229]/255), 'missing_color');
if size(p.missing_color,1) ~= 1
    error('ColorMap:InvalidColors', 'missing_color must be one RGB row.');
end
p.missing_label = text_value(option(input,'missing_label','NA'),'missing_label',false);
p.annotate = choice(option(input,'annotate','auto'),'annotate',{'auto','on','off'});
p.value_format = text_value(option(input,'value_format','%g'),'value_format',false);
if isempty(regexp(p.value_format,'^%[+]?(?:\.(?:\d|1[0-7]))?[eEfFgG]$','once'))
    error('ColorMap:InvalidFormat', 'value_format must be one numeric format such as %%g or %%.2f (0 to 17 decimal places).');
end
for field = {'title','x_label','y_label','color_label'}
    name = field{1};
    p.(name) = text_value(option(input,name,''),name,true);
end
p.display = option(input,'display',struct());
if ~isstruct(p.display) || ~isscalar(p.display) || ...
        any(~ismember(fieldnames(p.display),{'title','x_label','y_label','color_label'}))
    error('ColorMap:InvalidDisplay', 'display accepts text atoms keyed by title, x_label, y_label, and color_label.');
end

[nr,nc] = size(p.values);
if strcmp(p.geometry,'grid')
    reject_fields(input,{'row_labels','column_labels'},'a coordinate grid');
    [p.x_edges,p.x_ticks,p.x_tick_labels,p.x_ticks_auto] = grid_axis(input,'x',nc);
    [edges,ticks,p.y_tick_labels,p.y_ticks_auto] = grid_axis(input,'y',nr);
    p.y_edges = 1-edges;
    p.y_ticks = 1-ticks;
else
    reject_fields(input,{'x_edges','y_edges','x_centers','y_centers','x_ticks','y_ticks'},'a labeled matrix');
    p.x_edges = (0:nc)/nc;
    p.y_edges = (0:nr)/nr;
    p.x_ticks = ((1:nc)-0.5)/nc;
    p.y_ticks = ((1:nr)-0.5)/nr;
    p.x_tick_labels = labels(required(input,'column_labels'),nc,'column_labels');
    p.y_tick_labels = labels(required(input,'row_labels'),nr,'row_labels');
    p.x_ticks_auto = false;
    p.y_ticks_auto = false;
end
p.categories = struct();
p.category_indices = [];
if strcmp(p.scale,'numeric')
    reject_fields(input,{'categories'},'a numeric scale');
    p = numeric_colors(input,p,scheme);
else
    reject_fields(input,{'reference','limits','color_ticks','colors'},'a categorical scale');
    p = category_colors(input,p,scheme);
end
if any(p.missing(:))
    rgb = reshape(p.rgb,[],3);
    used = [rgb(~p.missing(:),:);p.bar_colors];
    if ismember(p.missing_color,used,'rows')
        if present(input,'missing_color')
            error('ColorMap:MissingColorConflict','The requested missing_color matches a data color. Select a distinct missing color.');
        end
        % Prefer the most distinguishable of a few neutrals when gray already encodes data.
        choices = uint8([250 250 250;40 40 40;150 150 150;95 95 95;210 210 210]);
        used = double(unique(used,'rows'));
        distances = zeros(size(choices,1),1);
        for i = 1:numel(distances)
            distances(i) = min(sum((used-double(choices(i,:))).^2,2));
        end
        [distance,id] = max(distances);
        if distance == 0
            error('ColorMap:MissingColorConflict','The data use every default missing swatch. Provide a distinct missing_color.');
        end
        p.missing_color = choices(id,:);
        rgb(p.missing(:),:) = repmat(p.missing_color,nnz(p.missing),1);
        p.rgb = reshape(rgb,[size(p.values),3]);
    end
end
end

function [bounds,tick_pos,tick_labels,auto] = grid_axis(s,id,count)
edge_key = [id '_edges']; center_key = [id '_centers']; tick_key = [id '_ticks'];
has_edges = present(s,edge_key); has_centers = present(s,center_key);
if has_centers
    centers = coordinates(s.(center_key),count,center_key);
end
if has_edges
    edges = coordinates(s.(edge_key),count+1,edge_key);
    if has_centers
        lo = min(edges(1:end-1),edges(2:end)); hi = max(edges(1:end-1),edges(2:end));
        if any(centers <= lo | centers >= hi)
            error('ColorMap:InvalidCoordinates','Each %s must fall inside its own cell.',center_key);
        end
    end
elseif has_centers && count > 1
    half_steps = diff(centers)/2;
    edges = [centers(1)-half_steps(1), centers(1:end-1)+half_steps, centers(end)+half_steps(end)];
else
    error('ColorMap:MissingCoordinates','Provide %s, or at least two ordered %s to infer boundaries.',edge_key,center_key);
end
extent = [min(edges),max(edges)];
if ~all(isfinite(edges)) || ~isfinite(diff(extent)) || diff(extent) <= 0 || any(diff(edges)==0)
    error('ColorMap:InvalidCoordinates','%s does not define representable cell boundaries.',edge_key);
end
bounds = (edges-extent(1))/diff(extent);
if any(diff(bounds)==0)
    error('ColorMap:InvalidCoordinates','%s collapses a cell at the displayed coordinate precision.',edge_key);
end
auto = ~present(s,tick_key);
ticks = scale_ticks(s,tick_key,extent);
tick_pos = (ticks-extent(1))/diff(extent);
tick_labels = number_labels(ticks);
end

function p = numeric_colors(s,p,scheme)
data = p.values(~p.missing);
has_ref = present(s,'reference');
if has_ref
    ref = vector(s.reference,'reference');
    if ~isscalar(ref)
        error('ColorMap:InvalidReference','reference must be one finite numeric value.');
    end
    scheme_field = 'diverging_colors';
else
    scheme_field = 'sequential_colors';
end
if present(s,'colors')
    colors = rgb8(s.colors,'colors');
elseif isfield(scheme,scheme_field)
    colors = rgb8(scheme.(scheme_field),scheme_field);
else
    error('ColorMap:MissingPalette','Color scheme %s has no %s. Supply panel.colors or select a scheme with this ramp.', ...
        scheme.id,scheme_field);
end
n = size(colors,1);
if n < 2 || (has_ref && mod(n,2) == 0)
    error('ColorMap:InvalidColors','Supply at least two stops, or an odd number (at least three) for a reference-centered ramp.');
end
if present(s,'limits')
    lim = vector(s.limits,'limits');
    if numel(lim) ~= 2 || lim(2) <= lim(1) || any(data < lim(1) | data > lim(2))
        error('ColorMap:InvalidLimits','limits must increase from low to high and cover all observed values.');
    end
elseif isempty(data)
    error('ColorMap:MissingLimits','Provide limits for an entirely missing numeric panel.');
elseif has_ref
    radius = max(abs(data-ref));
    lim = [ref-radius, ref+radius];
else
    lim = [min(data),max(data)];
end
span = diff(lim);
if ~isfinite(span)
    error('ColorMap:InvalidLimits','The color scale span must be finite.');
end
p.bar_ticks_auto = ~present(s,'color_ticks');
if span == 0
    % A constant observation has no measurable range. Give it one swatch and tick.
    if ~p.bar_ticks_auto && ~isequal(vector(s.color_ticks,'color_ticks'),lim(1))
        error('ColorMap:InvalidTicks','A single-value colorbar supports only the observed value as a tick.');
    end
    neutral = uint8(interp1(linspace(0,1,n),double(colors),0.5));
    p.bar_colors = [neutral;neutral]; p.bar_stops = [0 1]; p.bar_ticks = 0.5;
    p.bar_tick_labels = number_labels(lim(1));
    rgb = repmat(neutral,numel(p.values),1);
else
    p.bar_colors = colors;
    if has_ref
        if ref <= lim(1) || ref >= lim(2)
            error('ColorMap:InvalidReference','For a diverging ramp, reference must be strictly inside limits.');
        end
        mid = (ref-lim(1))/span;
        lower = linspace(0,mid,(n+1)/2);
        upper = linspace(mid,1,(n+1)/2);
        p.bar_stops = [lower,upper(2:end)];
    else
        p.bar_stops = linspace(0,1,n);
    end
    raw_ticks = scale_ticks(s,'color_ticks',lim);
    p.bar_ticks = (raw_ticks-lim(1))/span;
    p.bar_tick_labels = number_labels(raw_ticks);
    rgb = zeros(numel(p.values),3,'uint8');
    if ~isempty(data)
        rgb(~p.missing,:) = uint8(interp1(p.bar_stops,double(colors),(data(:)-lim(1))/span));
    end
end
rgb(p.missing(:),:) = repmat(p.missing_color,nnz(p.missing),1);
p.rgb = reshape(rgb,[size(p.values),3]);
end

function p = category_colors(s,p,scheme)
c = required(s,'categories');
if ~isstruct(c) || ~isscalar(c)
    error('ColorMap:InvalidCategories','categories must be one struct with codes, labels, and colors or palette_indices.');
end
codes = vector(required(c,'codes'),'categories.codes');
if numel(unique(codes)) ~= numel(codes)
    error('ColorMap:InvalidCategories','Category codes must be distinct.');
end
names = labels(required(c,'labels'),numel(codes),'categories.labels');
if present(c,'colors')
    colors = rgb8(c.colors,'categories.colors');
elseif present(c,'palette_indices')
    ids = vector(c.palette_indices,'categories.palette_indices');
    palette = select_palette(scheme,'flat_categories',[],option(c,'palette',''));
    if any(ids ~= fix(ids) | ids < 1 | ids > size(palette,1))
        error('ColorMap:InvalidCategories','categories.palette_indices must index rows of the selected scheme.');
    end
    colors = rgb8(palette(ids,:), 'categorical_colors');
else
    error('ColorMap:MissingPalette','Provide verified categories.colors or select scheme rows via categories.palette_indices.');
end
if size(colors,1) ~= numel(codes)
    error('ColorMap:InvalidCategories','One RGB row and one label are required for each code.');
end
[found,indices] = ismember(p.values,codes);
if any(~found(:) & ~p.missing(:))
    error('ColorMap:UnknownCategory','The category mapping omits an observed code.');
end
indices(p.missing) = 0;
p.category_indices = indices;
p.categories = struct('codes',codes,'labels',{names});
table = [p.missing_color;colors];
p.rgb = reshape(table(indices(:)+1,:),[size(p.values),3]);
p.bar_colors = colors;
p.bar_stops = [];
p.bar_ticks = ((1:numel(codes))-0.5)/numel(codes);
p.bar_tick_labels = names;
p.bar_ticks_auto = false;
end

function ticks = scale_ticks(s,key,lim)
if present(s,key)
    ticks = vector(s.(key),key);
    if numel(unique(ticks)) ~= numel(ticks) || any(ticks<lim(1) | ticks>lim(2))
        error('ColorMap:InvalidTicks','%s must contain distinct in-range positions.',key);
    end
    return
end
target = diff(lim)/4;
steps = [1 2 2.5 5 10]*10^floor(log10(target));
[~,i] = min(abs(steps-target));
step = steps(i);
if ~isfinite(step) || step<=0 || any(abs(lim/step)>=flintmax)
    ticks = lim;
    return
end
ticks = (ceil(lim(1)/step):floor(lim(2)/step))*step;
ticks = ticks(ticks>=lim(1) & ticks<=lim(2));
if numel(ticks)<2, ticks=lim; end
end

function names = number_labels(values)
for precision = 6:17
    format = sprintf('%%.%dg',precision);
    names = arrayfun(@(v) strrep(sprintf(format,v),'-',char(8722)), values,'UniformOutput',false);
    if numel(unique(names))==numel(values), break; end
end
end

function values = coordinates(raw,count,key)
values = vector(raw,key);
if numel(values)~=count || ~(all(diff(values)>0) || all(diff(values)<0))
    error('ColorMap:InvalidCoordinates','%s must contain %d strictly monotone coordinates.',key,count);
end
end

function rows = rgb8(raw,key)
if ~isnumeric(raw) || ~isreal(raw) || ~ismatrix(raw) || isempty(raw) || size(raw,2)~=3 || ...
        any(~isfinite(raw(:)) | raw(:)<0 | raw(:)>1)
    error('ColorMap:InvalidColors','%s must contain finite RGB rows between zero and one.',key);
end
rows = uint8(255*double(raw));
end

function values = vector(raw,key)
if ~isnumeric(raw) || ~isreal(raw) || ~isvector(raw) || isempty(raw) || any(~isfinite(raw(:)))
    error('ColorMap:InvalidVector','%s must be a nonempty finite real numeric vector.',key);
end
values = reshape(exact_double(raw,key),1,[]);
end

function values = exact_double(raw,key)
values = full(double(raw));
if ~isinteger(raw), return; end
% At the positive integer limit, rounding and a saturating cast can mask loss.
rounds_past_limit = (isa(raw,'int64') && any(values(:)==2^63)) || ...
    (isa(raw,'uint64') && any(values(:)==2^64));
if rounds_past_limit || any(cast(values(:),'like',raw)~=raw(:))
    error('ColorMap:InvalidValues','%s contains integers that cannot be reliably distinguished in double precision.',key);
end
end

function vals = labels(raw,count,key)
if ischar(raw) && isrow(raw), raw = {raw}; end
if isstring(raw), raw = num2cell(raw); end
if ~iscell(raw) || ~isvector(raw) || numel(raw)~=count
    error('ColorMap:InvalidLabels','%s must supply one text label per corresponding entry.',key);
end
vals = cellfun(@(v) text_value(v,key,false),reshape(raw,1,[]),'UniformOutput',false);
end

function val = choice(raw,key,choices)
val = text_value(raw,key,false);
if ~ismember(val,choices), error('ColorMap:InvalidOption','Invalid %s: %s.',key,val); end
end

function val = text_value(raw,key,allow_empty)
if ~(ischar(raw) && (isrow(raw) || isempty(raw))) && ~(isstring(raw) && isscalar(raw) && ~ismissing(raw))
    error('ColorMap:InvalidText','%s must be scalar text.',key);
end
val = char(raw);
if (~allow_empty && isempty(strtrim(val))) || any(double(val)<32)
    error('ColorMap:InvalidText','%s must contain readable single-line text.',key);
end
end

function value = required(s,key)
if ~present(s,key), error('ColorMap:MissingField','Missing required panel field: %s.',key); end
value=s.(key);
end

function value = option(s,key,fallback)
if present(s,key), value=s.(key); else, value=fallback; end
end

function yes = present(s,key)
yes = isfield(s,key) && ~isempty(s.(key));
end

function reject_fields(s,keys,kind)
for k = 1:numel(keys)
    if present(s,keys{k})
        error('ColorMap:ConflictingMetadata','%s is incompatible with %s.',keys{k},kind);
    end
end
end
