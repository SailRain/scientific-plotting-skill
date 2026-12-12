function tests = test_2d_color_maps
%TEST_2D_COLOR_MAPS Check the public color-map renderer and packaged demo.
tests = functiontests(localfunctions);
end

function setupOnce(testCase)
root = fileparts(fileparts(mfilename('fullpath')));
testCase.TestData.old_path = path;
addpath(fullfile(root,'scientific-plotting','scripts'),'-begin');
testCase.TestData.directory = tempname;
mkdir(testCase.TestData.directory);
end

function teardownOnce(testCase)
path(testCase.TestData.old_path);
end

function testFivePlacementsAndOutputFiles(testCase)
result = demo_2d_color_maps(fullfile(testCase.TestData.directory,'demo'));
widths = [100 100 170 82.5 82.5];
for k = 1:numel(widths)
    actual = result{k};
    verifyEqual(testCase,actual.width_mm,widths(k),'AbsTol',0.1);
    verifyTrue(testCase,isfile(actual.pdf));
    verifyTrue(testCase,isfile(actual.preview));
    verifyTrue(testCase,isfile(actual.svg));
    png = imfinfo(actual.preview);
    verifyLessThanOrEqual(testCase,abs(png.Width-widths(k)*600/25.4),1.05);
    svg = fileread(actual.svg);
    verifyFalse(testCase,contains(svg,'<image'));
    verifyTrue(testCase,contains(svg,'panel-1-colorbar-frame'));
    verifyEqual(testCase,contains(svg,'panel-2-colorbar-frame'),ismember(k,[3 5]));
end
normal = fileread(result{3}.svg);
compact = fileread(result{5}.svg);
verifyTrue(testCase,contains(normal,'0.90'));
verifyFalse(testCase,contains(compact,'0.90'));
verifyTrue(testCase,contains(compact,'NA'));
end

function testAvailableWidthAndExactWidth(testCase)
panel = numeric_grid();
opts = struct('output_prefix',fullfile(testCase.TestData.directory,'widths'), ...
    'available_width_mm',90);
a = render_2d_color_maps(panel,opts);
verifyEqual(testCase,a.width_mm,90,'AbsTol',0.1);
opts.width_mm = 80;
a = render_2d_color_maps(panel,opts);
verifyEqual(testCase,a.width_mm,80,'AbsTol',0.1);
opts.width_mm = 100;
verifyError(testCase,@() render_2d_color_maps(panel,opts),'ColorMap:WidthConflict');
end

function testNumericAndCategoricalUseDifferentBars(testCase)
p = numeric_grid();
p.scale = 'categorical';
p.categories = struct('codes',[30 -2 9],'labels',{{'Fast','Quiet','S & F'}}, ...
    'colors',[1 0 0; 0 1 0; 0 0 1]);
p.values = [30 9 -2; -2 9 30];
opts.output_prefix = fullfile(testCase.TestData.directory,'category');
out = render_2d_color_maps(p,opts);
s = fileread(out.svg);
verifyTrue(testCase,contains(s,'Fast') && contains(s,'Quiet') && contains(s,'S &amp; F'));
verifyFalse(testCase,contains(s,'<linearGradient'));
end

function testRequestedCellValuesMustFit(testCase)
p.geometry = 'matrix';
p.scale = 'numeric';
p.row_labels = {'Left','Right'};
p.column_labels = cellstr(compose('N%d',1:12));
p.values = reshape(linspace(-1,1,24),2,12);
p.annotate = 'on';
p.value_format = '%.6f';
opts = struct('output_prefix',fullfile(testCase.TestData.directory,'crowded'), ...
    'placement','two-column-document-single-column');
verifyError(testCase,@() render_2d_color_maps({p p},opts),'ColorMap:WidthConflict');
end

function testNamedCategoricalPalettesAndNumericOverride(testCase)
scheme = load_color_scheme('random_boat');
opts = struct('scheme_id',scheme.id, ...
    'output_prefix',fullfile(testCase.TestData.directory,'named_categories'));
p = numeric_grid();
p.scale = 'categorical';
p.color_label = 'Class';
p.categories = struct('codes',[4 1 2],'labels',{{'C','A','B'}},'palette_indices',[11 1 6]);
q = p;
q.categories.palette = 'blue_yellow_categories';
out = render_2d_color_maps({p,q},opts);
img = imread(out.preview);
palettes = {scheme.named_palettes.warm_categories,scheme.named_palettes.blue_yellow_categories};
for i = 1:2
    palette = palettes{i}(p.categories.palette_indices,:);
    box = svg_box(out.svg,sprintf('panel-%d-colorbar-frame',i));
    for k = 1:3
        verify_pixel(testCase,img,box,.5,1-(k-.5)/3,255*palette(k,:));
    end
    box = svg_box(out.svg,sprintf('panel-%d-frame',i));
    verify_pixel(testCase,img,box,.8,.98,255*palette(1,:)); % Last cell, first source row.
end
q.categories.palette = 'ochre';
verifyError(testCase,@() render_2d_color_maps(q,opts),'ColorScheme:InvalidPalette');
q.categories.colors = [1 0 0;0 1 0;0 0 1];
n = numeric_grid();
verifyError(testCase,@() render_2d_color_maps(n,opts),'ColorMap:MissingPalette');
n.colors = [0 0 0;1 1 1];
opts.output_prefix = fullfile(testCase.TestData.directory,'named_overrides');
out = render_2d_color_maps({q,n},opts);
img = imread(out.preview);
box = svg_box(out.svg,'panel-1-colorbar-frame');
verify_pixel(testCase,img,box,.5,5/6,[255 0 0]);
end

function testRejectedMetadata(testCase)
p = numeric_grid();
opts.output_prefix = fullfile(testCase.TestData.directory,'invalid');
p.x_edges = [0 1 0.5 2];
checkRejected(testCase,p,opts);
p = numeric_grid();
p.scale = 'categorical';
p.categories = struct('codes',[1 2],'labels',{{'A','B'}},'colors',[1 0 0;0 1 1]);
checkRejected(testCase,p,opts); % Code 4 is present and has no category entry.
end

function checkRejected(testCase,p,opts)
failed = false;
try
    render_2d_color_maps(p,opts);
catch ex
    failed = true;
    verifyNotEmpty(testCase,ex.identifier);
end
verifyTrue(testCase,failed,'Invalid panel metadata should be rejected.');
verifyFalse(testCase,isfile([opts.output_prefix '.svg']));
end

function p = numeric_grid()
p = struct('geometry','grid','scale','numeric','values',[1 2 4;4 2 1], ...
    'x_edges',[-1 -0.8 0.5 2],'y_edges',[0 0.1 2], ...
    'x_label','Drive','y_label','Gain','color_label','Hz');
end

function testDescendingBoundsAndNeutralReference(testCase)
p = numeric_grid();
p.x_edges = [7 5 1 -2];
p.y_edges = [6 4 -1];
p.limits = [-4 8];
p.reference = 0;
p.values = [-4 -2 0; 2 4 8];
opts.output_prefix = fullfile(testCase.TestData.directory,'descending');
a = render_2d_color_maps(p,opts);
scheme = load_color_scheme();
palette = 255*scheme.diverging_colors;
neutral = (size(palette,1)+1)/2;
box = svg_box(a.svg,'panel-1-frame');
img = imread(a.preview);
% Original first row is at the top, first column at the right.
verify_pixel(testCase,img,box,8/9,1/7,palette(1,:));
verify_pixel(testCase,img,box,1.5/9,1/7,palette(neutral,:));
verify_pixel(testCase,img,box,1.5/9,4.5/7,palette(end,:));
bar = svg_box(a.svg,'panel-1-colorbar-frame');
verify_pixel(testCase,img,bar,.5,2/3,palette(neutral,:));
end

function testDenseGridEdgesAndCategoryOrder(testCase)
n = 500;
[row,col] = ndgrid(0:n-1,0:n-1);
codes = [30 -2 9];
colors = [.12 .55 .75; .85 .28 .09; .23 .68 .35];
p = struct('geometry','grid','scale','categorical', ...
    'values',codes(1+mod(row+col,3)), 'x_edges',0:n,'y_edges',0:n);
p.categories = struct('codes',codes,'labels',{{'Third','First','Second'}},'colors',colors);
opts.output_prefix = fullfile(testCase.TestData.directory,'dense');
actual = render_2d_color_maps(p,opts);
img = imread(actual.preview);
box = svg_box(actual.svg,'panel-1-frame');
for r = [1 152 n]
    for c = [1 91 n]
        verify_pixel(testCase,img,box,(c-.5)/n,1-(r-.5)/n,colors(1+mod(r+c-2,3),:)*255);
    end
end
bar = svg_box(actual.svg,'panel-1-colorbar-frame');
for i=1:3
    verify_pixel(testCase,img,bar,.5,1-(i-.5)/3,colors(i,:)*255);
end
end

function box = svg_box(path,id)
doc = xmlread(path);
nodes = doc.getElementsByTagName('rect');
for k=0:nodes.getLength()-1
    node = nodes.item(k);
    if strcmp(char(node.getAttribute('id')),id)
        attrs = {'x','y','width','height'};
        box = cellfun(@(name) str2double(char(node.getAttribute(name))),attrs);
        return
    end
end
error('ColorMapTest:MissingFrame','No frame named %s.',id);
end

function verify_pixel(testCase,img,box,u,v,expected)
% The SVG viewBox is expressed in physical points. Sample the 600 dpi PDF proof.
x = 1+floor((box(1)+u*box(3))*600/72);
y = 1+floor((box(2)+v*box(4))*600/72);
rgb = reshape(double(img(y,x,:)),1,[]);
verifyEqual(testCase,rgb,double(expected),'AbsTol',3);
end
