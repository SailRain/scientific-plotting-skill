function catalog = list_color_schemes()
%LIST_COLOR_SCHEMES Discover available color scheme IDs and display names.
%   The catalog is sorted by ID. Place a definition under assets/color-schemes
%   with the scheme ID as its JSON filename to make it discoverable.
root = fileparts(fileparts(mfilename('fullpath')));
entries = dir(fullfile(root,'assets','color-schemes','*.json'));
filenames = {entries(~[entries.isdir]).name};
catalog = struct('id',{},'display_name',{});
for k = 1:numel(filenames)
    name = filenames{k};
    if isempty(regexp(name,'^[a-z][a-z0-9_-]*\.json$','once'))
        continue
    end
    [~,id] = fileparts(name);
    scheme = read_color_scheme_file(fullfile(root,'assets','color-schemes',name),id);
    catalog(end+1) = struct('id',id,'display_name',scheme.display_name); %#ok<AGROW>
end
[~,order] = sort({catalog.id});
catalog = catalog(order);
end
