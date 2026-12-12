function tests = test_color_schemes
%TEST_COLOR_SCHEMES Check shared palettes, validation, and slice integration.
%   Fixture JSON, synthetic MAT inputs, and figures stay in a temporary
%   directory outside the repository. Loader checks do not require a font.
tests = functiontests(localfunctions);
end

function setupOnce(testCase)
repo_root = fileparts(fileparts(mfilename('fullpath')));
testCase.TestData.original_path = path;
testCase.TestData.scripts_dir = fullfile(repo_root, 'scientific-plotting', 'scripts');
testCase.TestData.output_dir = tempname(tempdir);
mkdir(testCase.TestData.output_dir);
addpath(testCase.TestData.scripts_dir, '-begin');
clear load_color_scheme;
fprintf('Color-scheme verification outputs: %s\n', testCase.TestData.output_dir);
end

function teardownOnce(testCase)
restore_loader(testCase.TestData.original_path);
end

function testDefaultAndExactSailRainColors(testCase)
scheme = load_color_scheme();
verifyEqual(testCase, scheme, load_color_scheme('sailrain'));
verifyEqual(testCase, scheme, load_color_scheme("sailrain"));
verifyEqual(testCase, scheme.id, 'sailrain');
verifyEqual(testCase, scheme.display_name, 'SailRain');
verifyEqual(testCase, scheme.author, 'SailRain');
verifyNotEmpty(testCase, scheme.source_note);
verifyEqual(testCase, scheme.categorical_colors, expected_categorical_colors());
verifyEqual(testCase, scheme.waveform_colors, [1, 0, 0; 0, 0, 1; 0, 0, 0]);
verifyEqual(testCase, scheme.phase_trajectory_color, [0, 0.75, 0.75]);
verifyEqual(testCase, scheme.categorical_source_labels, ...
    {'RS', 'P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7', 'P8', 'P9', 'MP', 'CH', 'UB'});
end

function testColorMapRampsAndLegacySchemes(testCase)
scheme = load_color_scheme();
verifyEqual(testCase, uint8(255*scheme.sequential_colors), uint8([243 248 242; 202 231 214; ...
    145 208 193; 82 176 173; 38 133 146; 25 89 111; 20 53 77]));
verifyEqual(testCase, uint8(255*scheme.diverging_colors), uint8([50 82 136; 98 140 181; ...
    167 195 214; 245 246 243; 232 188 162; 202 123 91; 143 66 51]));
legacy = rmfield(scheme, {'sequential_colors','diverging_colors'});
verifyEqual(testCase, load_fixture(testCase,jsonencode(legacy)),legacy);
bad = scheme;
bad.diverging_colors = zeros(4,3);
verifyError(testCase, @() load_fixture(testCase,jsonencode(bad)), 'ColorScheme:InvalidColors');
bad.sequential_colors = [2 0 0; 0 0 0];
bad.diverging_colors = scheme.diverging_colors;
verifyError(testCase, @() load_fixture(testCase,jsonencode(bad)), 'ColorScheme:InvalidColors');
end

function testNamedPaletteRolesAndCounts(testCase)
s = load_color_scheme('random_boat');
pair = s.named_palettes.navy_vermilion;
triple = s.named_palettes.blue_orange_green;
verifyEqual(testCase,uint8(255*pair),uint8([31 58 147;213 94 0]));
verifyEqual(testCase,uint8(255*triple),uint8([0 114 178;213 94 0;0 158 115]));
verifyEqual(testCase,s.waveform_colors,pair);
verifyEqual(testCase,s.phase_trajectory_color,pair(1,:));
for role = {'series','phase'}
    verifyEqual(testCase,select_palette(s,role{1}),pair);
    verifyEqual(testCase,select_palette(s,role{1},1),pair(1,:));
    verifyEqual(testCase,select_palette(s,role{1},2),pair);
    verifyEqual(testCase,select_palette(s,role{1},3),triple);
    verifyError(testCase,@() select_palette(s,role{1},4),'ColorScheme:InsufficientColors');
end
verifyEqual(testCase,select_palette(s,'flat_categories'),s.categorical_colors);
verifyEqual(testCase,select_palette(s,'flat_categories'),s.named_palettes.warm_categories);
verifyEqual(testCase,select_palette(s,'slice_categories'),s.named_palettes.multicolor_categories);
verifyEqual(testCase,select_palette(s,'series',[],'ochre'),s.named_palettes.ochre);
verifyEqual(testCase,select_palette(s,'objects',[],'peach_sky'),s.named_palettes.peach_sky);
verifyError(testCase,@() select_palette(s,'series',2,'ochre'),'ColorScheme:InsufficientColors');
verifyError(testCase,@() select_palette(s,'objects'),'ColorScheme:InvalidPalette');
verifyError(testCase,@() select_palette(s,'phase',[],'diagram_fills'),'ColorScheme:InvalidPalette');
verifyError(testCase,@() select_palette(s,'flat_categories',1,'unknown'),'ColorScheme:InvalidPalette');
verifyError(testCase,@() select_palette(s,'numeric'),'ColorScheme:InvalidRole');
verifyError(testCase,@() select_palette(s,'series',1.5),'ColorScheme:InvalidCount');
legacy = load_color_scheme();
verifyEqual(testCase,select_palette(legacy,'series'),legacy.waveform_colors);
verifyEqual(testCase,select_palette(legacy,'slice_categories'),legacy.categorical_colors);
verifyError(testCase,@() select_palette(legacy,'phase',2),'ColorScheme:InsufficientColors');
end

function testInvalidNamedPaletteMetadata(testCase)
scheme = rmfield(load_color_scheme('random_boat'), ...
    {'waveform_colors','phase_trajectory_color','categorical_colors'});
bad = scheme;
bad.named_palettes.ochre = [2 0 0];
verifyError(testCase,@() load_fixture(testCase,jsonencode(bad),bad.id),'ColorScheme:InvalidColors');
bad = scheme;
bad.palette_groups.series{1} = 'absent';
verifyError(testCase,@() load_fixture(testCase,jsonencode(bad),bad.id),'ColorScheme:InvalidScheme');
bad = scheme;
bad.palette_defaults.series = {'blue_amber','absent'};
verifyError(testCase,@() load_fixture(testCase,jsonencode(bad),bad.id),'ColorScheme:InvalidScheme');
bad = scheme;
bad.palette_defaults.flat_categories = 'blue_amber';
verifyError(testCase,@() load_fixture(testCase,jsonencode(bad),bad.id),'ColorScheme:InvalidScheme');
end

function testNamedSliceAndSeriesExports(testCase)
s = load_color_scheme('random_boat');
palette = select_palette(s,'slice_categories');
categories = struct('codes',[12 -4 8],'labels',{{'A','B','C'}},'colors',palette([5 1 9],:));
slice = struct('x',[0 .2 1],'y',[10 50],'S',[12 -4 8;8 12 -4]);
prefix = fullfile(testCase.TestData.output_dir,'named_slice');
opts = struct('visible','off','output_prefix',prefix,'x_limits',[0 1], ...
    'y_limits',[10 50],'x_ticks',[0 .5 1],'y_ticks',[10 30 50]);
[fig,~,~] = render_slice_plots(slice,categories,'two-column-document-single-column',[],opts);
close(fig);
fig = openfig([prefix '.fig'],'invisible');
cleanup = onCleanup(@() close(fig));
verifyEqual(testCase,colormap(findall(fig,'Type','axes')),categories.colors);
verifyEqual(testCase,fig.UserData.category_codes,categories.codes);
check_swatch_pixels(testCase,[prefix '.png'],categories.colors);
clear cleanup;

% Exercise the series colors through a vector PDF and its own raster proof.
check_series_export(testCase,select_palette(s,'series',3),'named_series');
end

function check_series_export(testCase,colors,name)
fig = figure('Visible','off','Color','white');
cleanup = onCleanup(@() close(fig)); %#ok<NASGU>
ax = axes(fig);
ax.FontName = 'Times New Roman';
ax.FontSize = 8;
hold(ax,'on');
for k = 1:size(colors,1)
    plot(ax,[0 1],[k k],'Color',colors(k,:),'LineWidth',1);
end
ylim(ax,[0 size(colors,1)+1]);
fig.PaperUnits = 'centimeters';
fig.PaperSize = [7 3];
fig.PaperPosition = [0 0 7 3];
prefix = fullfile(testCase.TestData.output_dir,name);
print(fig,[prefix '.pdf'],'-dpdf','-painters');
[status,msg] = system(sprintf('pdftoppm -singlefile -r 600 -png "%s.pdf" "%s"',prefix,prefix));
assert(status == 0,'%s',msg);
check_swatch_pixels(testCase,[prefix '.png'],colors);
end

function check_swatch_pixels(testCase,filename,colors)
rgb = reshape(imread(filename),[],3);
for k = 1:size(colors,1)
    expected = uint8(255*colors(k,:));
    verifyGreaterThan(testCase,nnz(all(abs(double(rgb)-double(expected)) <= 2,2)),100);
end
end

function testIndependentOfWorkingDirectory(testCase)
expected = load_color_scheme();
previous_dir = pwd;
cleanup = onCleanup(@() cd(previous_dir)); %#ok<NASGU>
cd(testCase.TestData.output_dir);
verifyEqual(testCase, load_color_scheme(), expected);
verifyEqual(testCase, load_color_scheme('sailrain'), expected);
end

function testInvalidAndUnknownIds(testCase)
invalid_ids = {[], 7, '', "", "  ", ["sailrain", "other"], '../sailrain', 'sailrain.json'};
for k = 1:numel(invalid_ids)
    verifyError(testCase, @() load_color_scheme(invalid_ids{k}), 'ColorScheme:InvalidId');
end
verifyError(testCase, @() load_color_scheme('missing_scheme'), 'ColorScheme:UnknownScheme');
verifyError(testCase, @() load_color_scheme('unknown display name'), 'ColorScheme:UnknownScheme');
verifyEqual(testCase,load_color_scheme(' SailRain '),load_color_scheme('sailrain'));
end

function testMalformedJsonAndMetadata(testCase)
verifyError(testCase, @() load_fixture(testCase, '{not valid JSON'), 'ColorScheme:InvalidJson');
scheme = load_color_scheme();
required = {'id', 'display_name', 'author', 'source_note'};
for k = 1:numel(required)
    bad = rmfield(scheme, required{k});
    verifyError(testCase, @() load_fixture(testCase, jsonencode(bad)), 'ColorScheme:InvalidScheme');
    bad = scheme;
    bad.(required{k}) = '';
    verifyError(testCase, @() load_fixture(testCase, jsonencode(bad)), 'ColorScheme:InvalidScheme');
end
bad = scheme;
bad.id = 'different_id';
verifyError(testCase, @() load_fixture(testCase, jsonencode(bad)), 'ColorScheme:InvalidScheme');
end

function testInvalidRgbData(testCase)
scheme = load_color_scheme();
fields = {'categorical_colors', 'waveform_colors', 'phase_trajectory_color'};
for k = 1:numel(fields)
    invalid_colors = {[], [0, 1], zeros(2, 2), [0, 0, 2], [0, -0.1, 0], ...
        [0, NaN, 0], [0, Inf, 0], 'cyan'};
    for j = 1:numel(invalid_colors)
        bad = scheme;
        bad.(fields{k}) = invalid_colors{j};
        verifyError(testCase, @() load_fixture(testCase, jsonencode(bad)), 'ColorScheme:InvalidColors');
    end
end
bad = scheme;
bad.phase_trajectory_color = [0, 0.75, 0.75; 1, 0, 0];
verifyError(testCase, @() load_fixture(testCase, jsonencode(bad)), 'ColorScheme:InvalidColors');
empty = rmfield(scheme,[fields,{'categorical_source_labels','sequential_colors','diverging_colors'}]);
verifyError(testCase,@() load_fixture(testCase,jsonencode(empty)),'ColorScheme:InvalidColors');
bad = rmfield(scheme,'categorical_colors');
verifyError(testCase,@() load_fixture(testCase,jsonencode(bad)),'ColorScheme:InvalidScheme');
end

function testAdditionalSchemeAndSingleRgbRows(testCase)
scheme = load_color_scheme();
scheme.id = 'future_author';
scheme.display_name = 'Synthetic fixture';
scheme.author = 'Synthetic author';
scheme.categorical_colors = [0.1, 0.2, 0.3];
scheme.waveform_colors = [0.4, 0.5, 0.6];
scheme = rmfield(scheme, 'categorical_source_labels');
actual = load_fixture(testCase, jsonencode(scheme), 'future_author');
verifyEqual(testCase, actual.id, 'future_author');
verifyEqual(testCase, actual.categorical_colors, [0.1, 0.2, 0.3]);
verifyEqual(testCase, actual.waveform_colors, [0.4, 0.5, 0.6]);
verifyEqual(testCase, actual.phase_trajectory_color, [0, 0.75, 0.75]);
end

function testAddedWaveformOnlyScheme(testCase)
[asset_dir,cleanup] = installed_fixture(testCase); %#ok<ASGLU>
before = list_color_schemes();
fixture = struct('id','woven','display_name','Synthetic / Amber','author','Test fixture', ...
    'source_note','Synthetic test colors.','waveform_colors',[.12 .35 .65;.8 .4 .12]);
write_fixture(asset_dir,fixture.id,jsonencode(fixture));
catalog = list_color_schemes();
verifyEqual(testCase,{catalog.id},sort([{before.id},{fixture.id}]));
verifyEqual(testCase,{catalog(strcmp({catalog.id},fixture.id)).display_name},{fixture.display_name});
s = load_color_scheme('  synTHEtic / amber  ');
verifyEqual(testCase,s,load_color_scheme('woven'));
colors = select_palette(s,'series',2);
verifyEqual(testCase,colors,fixture.waveform_colors);
check_series_export(testCase,colors,'discovered_series');
verifyError(testCase,@() select_palette(s,'phase'),'ColorScheme:MissingPalette');
verify_missing_palette(testCase,@() select_palette(s,'flat_categories'), ...
    'ColorScheme:MissingPalette',s.id,'flat_categories');
end

function testAddedRampOnlyScheme(testCase)
[asset_dir,cleanup] = installed_fixture(testCase); %#ok<ASGLU>
s = struct('id','only_ramp','display_name','Synthetic tones','author','Test fixture', ...
    'source_note','Synthetic color scale.','sequential_colors',[.25 .1 .4;.75 .8 .35]);
write_fixture(asset_dir,s.id,jsonencode(s));
catalog = list_color_schemes();
verifyTrue(testCase,ismember(s.id,{catalog.id}));
scheme = load_color_scheme(s.display_name);
verifyEqual(testCase,scheme,load_color_scheme(s.id));
verifyError(testCase,@() select_palette(scheme,'series',1),'ColorScheme:MissingPalette');
p = struct('geometry','matrix','scale','numeric','row_labels',{{'A','B'}}, ...
    'column_labels',{{'X','Y'}},'values',[1 2;3 4]);
opts = struct('scheme_id',s.display_name,'output_prefix',fullfile(testCase.TestData.output_dir,'discovered_map'));
out = render_2d_color_maps(p,opts);
check_swatch_pixels(testCase,out.preview,s.sequential_colors);
p.reference = 0;
verify_missing_palette(testCase,@() render_2d_color_maps(p,opts), ...
    'ColorMap:MissingPalette',s.id,'diverging_colors');
end

function verify_missing_palette(testCase,operation,identifier,scheme_id,role)
try
    operation();
catch exception
    verifyEqual(testCase,exception.identifier,identifier);
    verifyTrue(testCase,contains(exception.message,scheme_id) && contains(exception.message,role));
    return
end
verifyFail(testCase,'The missing palette should be reported for the requested role.');
end

function testDiscoveryAmbiguityAndExactId(testCase)
[asset_dir,cleanup] = isolated_loader(testCase); %#ok<ASGLU>
s = struct('id','blue','display_name','Blue','author','Test fixture', ...
    'source_note','Synthetic test colors.','phase_trajectory_color',[.2 .3 .5]);
write_fixture(asset_dir,s.id,jsonencode(s));
s.id = 'blue-alternative';
write_fixture(asset_dir,s.id,jsonencode(s));
write_fixture(asset_dir,'._skip','unreadable catalog entry');
catalog = list_color_schemes();
verifyEqual(testCase,{catalog.id},{'blue','blue-alternative'});
verifyError(testCase,@() load_color_scheme('BLUE'),'ColorScheme:AmbiguousName');
scheme = load_color_scheme('blue');
verifyEqual(testCase,scheme.id,'blue');
end

function testOrderedPartialNamedDefaultsAndLegacyCounts(testCase)
s = struct('id','test_candidate','display_name','Synthetic axes','author','Test fixture', ...
    'source_note','Synthetic palette capacities.');
s.named_palettes = struct('solo',[1 0 0],'duo',[0 1 0;0 0 1], ...
    'large',[1 0 0;0 1 0;0 0 1;1 1 0]);
s.palette_groups = struct('series',{{'large','solo','duo'}});
s.palette_defaults = struct('series',{{'solo','large','duo'}});
loaded = load_fixture(testCase,jsonencode(s),s.id);
verifyEqual(testCase,select_palette(loaded,'series',2),s.named_palettes.large(1:2,:));
verifyError(testCase,@() select_palette(loaded,'phase',3),'ColorScheme:MissingPalette');
named_only = load_fixture(testCase,jsonencode(rmfield(s,'palette_defaults')),s.id);
verifyEqual(testCase,select_palette(named_only,'series',[],'duo'),s.named_palettes.duo);
verifyError(testCase,@() select_palette(named_only,'series'),'ColorScheme:MissingPalette');

% Legacy files switched to the triple table at three even with a longer pair.
s.named_palettes.trio = [.1 .2 .3;.2 .3 .4;.3 .4 .5];
s.palette_groups.series{end+1} = 'trio';
s.palette_groups.categories = {'duo'};
s.palette_defaults = struct('series_pair','large','series_triple','trio','phase','solo', ...
    'flat_categories','duo','slice_categories','duo');
old = load_fixture(testCase,jsonencode(s),s.id);
verifyEqual(testCase,select_palette(old,'series',3),s.named_palettes.trio);
verifyEqual(testCase,select_palette(old,'phase',3),s.named_palettes.trio);
verifyError(testCase,@() select_palette(old,'phase',2),'ColorScheme:InsufficientColors');
end

function testExplicitRgbAndDemoPalette(testCase)
assert(any(strcmpi(listfonts, 'Times New Roman')), ...
    'ColorSchemeTests:MissingFont', 'Install Times New Roman before running figure checks.');
% Explicit RGB remains independent of the selected scheme and numeric codes.
categories.codes = [42, -4, 7];
categories.labels = {'Zeta', 'Alpha', 'Beta'};
categories.colors = [0.2, 0.4, 0.8; 0.95, 0.45, 0.1; 0.25, 0.65, 0.3];
slice = struct('x', [0, 0.2, 1], 'y', [10, 50], ...
    'S', [42, -4, 7; 7, 42, -4], 'metadata', struct('synthetic', true));
options = struct('visible', 'off', 'x_limits', [0, 1], 'y_limits', [10, 50], ...
    'x_ticks', [0, 0.5, 1], 'y_ticks', [10, 30, 50], ...
    'x_label', 'x, a.u.', 'y_label', 'y, a.u.');
[fig, ax, cb] = render_bifurcation_slices(slice, categories, options);
cleanup = onCleanup(@() close(fig));
verifyEqual(testCase, colormap(ax), categories.colors);
verifyEqual(testCase, fig.UserData.category_codes, categories.codes);
verifyEqual(testCase, cb.TickLabels(:), categories.labels(:));
surface = findall(ax, 'Type', 'surface');
verifyEqual(testCase, surface.CData(1:2, 1:3), [1, 2, 3; 3, 1, 2]);
clear cleanup;

output_dir = fullfile(testCase.TestData.output_dir, 'demo_palette');
[fig, ax, ~] = demo_bifurcation_slices(3, output_dir);
cleanup = onCleanup(@() close(fig));
scheme = load_color_scheme();
verifyEqual(testCase, colormap(ax), scheme.categorical_colors([1, 2, 12], :));
clear cleanup;
reopened = openfig(fullfile(output_dir, 'demo_3_slices.fig'), 'invisible');
cleanup = onCleanup(@() close(reopened)); %#ok<NASGU>
ax = findall(reopened, 'Type', 'axes');
verifyEqual(testCase, numel(ax), 1);
verifyEqual(testCase, colormap(ax), scheme.categorical_colors([1, 2, 12], :));
end

function scheme = load_fixture(testCase, json_text, scheme_id)
% Copy the loader to isolate invalid assets without touching the installation.
if nargin < 3
    scheme_id = 'sailrain';
end
[asset_dir,cleanup] = isolated_loader(testCase); %#ok<ASGLU>
write_fixture(asset_dir,scheme_id,json_text);
scheme = load_color_scheme(scheme_id);
end

function [asset_dir,cleanup] = installed_fixture(testCase)
installed = list_color_schemes();
definitions = fullfile(fileparts(testCase.TestData.scripts_dir),'assets','color-schemes');
[asset_dir,cleanup] = isolated_loader(testCase);
for k = 1:numel(installed)
    copyfile(fullfile(definitions,[installed(k).id '.json']),asset_dir);
end
end

function [asset_dir,cleanup] = isolated_loader(testCase)
fixture_root = tempname(testCase.TestData.output_dir);
scripts_dir = fullfile(fixture_root, 'scripts');
asset_dir = fullfile(fixture_root, 'assets', 'color-schemes');
mkdir(fullfile(scripts_dir,'private'));
mkdir(asset_dir);
copyfile(fullfile(testCase.TestData.scripts_dir, 'load_color_scheme.m'), scripts_dir);
copyfile(fullfile(testCase.TestData.scripts_dir,'list_color_schemes.m'),scripts_dir);
copyfile(fullfile(testCase.TestData.scripts_dir,'private','read_color_scheme_file.m'),fullfile(scripts_dir,'private'));
previous_path = path;
cleanup = onCleanup(@() restore_loader(previous_path));
addpath(scripts_dir, '-begin');
clear load_color_scheme list_color_schemes;
end

function write_fixture(asset_dir,id,json_text)
filename = fullfile(asset_dir, [id, '.json']);
file_id = fopen(filename, 'w');
assert(file_id ~= -1, 'ColorSchemeTests:FixtureWrite', 'Unable to write fixture JSON.');
file_cleanup = onCleanup(@() fclose(file_id));
fprintf(file_id, '%s', json_text);
end

function restore_loader(previous_path)
path(previous_path);
clear load_color_scheme list_color_schemes;
end

function colors = expected_categorical_colors()
% The user's original 13-row sequence is an independent regression oracle.
colors = [0.45, 0.45, 0.45; 0, 1, 1; 1, 0.70, 0.70; ...
    0.47, 0.86, 0.19; 0.42, 0.20, 0.47; 0.93, 0.55, 0.13; ...
    0.45, 0.75, 0.93; 0.99, 0.87, 0.07; 0.05, 0.55, 0.55; ...
    0.20, 0.20, 0.75; 0.64, 0.08, 0.18; 1, 0.10, 1; 0, 0, 0];
end
