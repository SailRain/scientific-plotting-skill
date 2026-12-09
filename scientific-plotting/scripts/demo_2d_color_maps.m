function outputs = demo_2d_color_maps(output_directory)
%DEMO_2D_COLOR_MAPS Render five placements from the two bundled synthetic CSVs.
%   OUTPUTS = DEMO_2D_COLOR_MAPS(OUTPUT_DIRECTORY) returns each render's
%   paths and physical size in sketch order. With no argument, use a new
%   temporary directory. These fixtures demonstrate display conventions.
if nargin < 1 || isempty(output_directory)
    output_directory = tempname;
end
source = fullfile(fileparts(fileparts(mfilename('fullpath'))), ...
    'assets', 'examples', 'color_maps');
[gain, drive, rates] = read_demo_table(fullfile(source, 'synthetic_firing_rate.csv'));
[rows, columns, weights] = read_demo_table(fullfile(source, 'synthetic_connection_weights.csv'));

% The CSV headers give bin centers. This fixture covers [0,1] on both axes.
% Its first data row is the lowest gain; matrix row one is the top source.
map.geometry = 'grid';
map.scale = 'numeric';
map.values = rates;
map.x_edges = fixture_edges(str2double(drive));
map.y_edges = fixture_edges(str2double(gain));
map.x_label = 'Input drive (a.u.)';
map.y_label = 'Coupling gain (a.u.)';
map.color_label = 'Hz';
map.limits = [0 50];
map.title = 'Synthetic firing-rate map';

matrix.geometry = 'matrix';
matrix.scale = 'numeric';
matrix.values = weights;
matrix.row_labels = rows;
matrix.column_labels = columns;
matrix.x_label = 'Target neuron';
matrix.y_label = 'Source neuron';
matrix.title = '(b) Connection weights';
matrix.color_label = 'Weight';
matrix.limits = [-1 1];
matrix.reference = 0;
matrix.value_format = '%.2f';

names = {'01_single_column','02_spanning_single','03_full_width_pair', ...
    '04_one_column_single','05_one_column_pair'};
placements = {'one-column-document-full-width','two-column-document-spanning', ...
    'two-column-document-spanning','two-column-document-single-column', ...
    'two-column-document-single-column'};
outputs = cell(size(names));
for k = 1:numel(names)
    panels = {map};
    if k == 3 || k == 5
        panels{1}.title = '(a) Firing rate';
        panels{2} = matrix;
    end
    if k == 5
        panels{1}.color_ticks = [0 25 50];
    end
    options = struct('placement', placements{k}, ...
        'output_prefix', fullfile(output_directory, names{k}));
    outputs{k} = render_2d_color_maps(panels, options);
end
fprintf('Synthetic 2D Color Maps: %s\n', output_directory);
end

function edges = fixture_edges(centers)
centers = centers(:)';
edges = [0, (centers(1:end-1) + centers(2:end)) / 2, 1];
end

function [rows, columns, values] = read_demo_table(file)
lines = strip(readlines(file));
cells = split(lines(lines ~= ""), ",");
rows = cellstr(cells(2:end, 1));
columns = cellstr(cells(1, 2:end));
raw = cells(2:end, 2:end);
values = str2double(raw);
assert(all(isfinite(values(:)) | raw(:) == "NA"), ...
    'ColorMapDemo:InvalidValue', 'Expected numerical data or NA in %s.', file);
end
