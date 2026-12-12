function output = render_2d_color_maps(panels, options)
%RENDER_2D_COLOR_MAPS Render one or two source-backed flat color maps.
%   OUTPUT = RENDER_2D_COLOR_MAPS(PANELS, OPTIONS) accepts one or two panel
%   structs in input order (a cell array permits different metadata fields).
%   OPTIONS.output_prefix specifies the output directory and filename stem.
%   Optional fields: placement, width_mm, available_width_mm, font_size_pt,
%   scheme_id, inkscape, pdftoppm. Dimensions describe the entire figure.
%   OUTPUT.svg, .pdf and .preview are absolute paths; .width_mm and
%   .height_mm give the publication dimensions. See the 2D Color Maps
%   reference for grid, matrix, classification, and numeric metadata.
    if nargin < 2 || ~isscalar(options) || ~isstruct(options) || ~isfield(options,'output_prefix')
        error('ColorMap:OutputPrefix','Supply options.output_prefix for the export.');
    end
    if isstruct(panels), panels = num2cell(panels); end
    if ~iscell(panels) || ~ismember(numel(panels),[1 2])
        error('ColorMap:PanelCount','Supply one or two panels in reading order.');
    end
    if isfield(options,'scheme_id') && ~isempty(options.scheme_id)
        scheme = load_color_scheme(options.scheme_id);
    else
        scheme = load_color_scheme();
    end
    count = numel(panels);
    placement = validatestring(option(options,'placement','one-column-document-full-width'), ...
        {'one-column-document-full-width','two-column-document-single-column','two-column-document-spanning'});
    inColumn = strcmp(placement,'two-column-document-single-column');
    compact = inColumn && count == 2;
    standardWidth = 100;
    if inColumn, standardWidth = 82.5; elseif count == 2, standardWidth = 170; end
    limit = option(options,'available_width_mm',[]);
    if ~isempty(limit), validateattributes(limit,{'numeric'},{'scalar','real','finite','positive'}); end
    width = option(options,'width_mm',[]);
    if isempty(width)
        width = standardWidth;
        if ~isempty(limit), width = min(width,limit); end
    end
    validateattributes(width,{'numeric'},{'scalar','real','finite','positive'});
    if ~isempty(limit) && width > limit
        error('ColorMap:WidthConflict','Requested width %.2f mm exceeds available width %.2f mm.',width,limit);
    end
    fs = option(options,'font_size_pt',8-double(compact));
    validateattributes(fs,{'numeric'},{'scalar','real','finite','positive'});
    if ~any(strcmpi(listfonts,'Times New Roman'))
        error('ColorMap:MissingFont','Install Times New Roman before rendering.');
    end
    % Fractional font metrics, in the same physical points as the SVG viewBox.
    frc = java.awt.font.FontRenderContext(java.awt.geom.AffineTransform(),true,true);
    fnt = java.awt.Font('Times New Roman',0,1).deriveFont(single(fs));
    if ~strcmpi(char(fnt.getFamily()),'Times New Roman')
        error('ColorMap:MissingFont','Times New Roman is unavailable for text measurement.');
    end
    ptPerMm = 72/25.4;
    W = width * ptPerMm;
    gutter = 5 * ptPerMm;
    if compact, gutter = 5; end
    pad = 2;
    for k = 1:count
        p = prepare_color_map_panel(panels{k},scheme);
        views(k) = panel_view(p,fs,compact,W,fnt,frc); %#ok<AGROW>
    end
    sideSpace = sum([views.left]) + sum([views.right]) + 2*pad + (count-1)*gutter;
    minFrame = max([views.minWidth]);
    required = (sideSpace+count*minFrame)/ptPerMm;
    % Starting widths may grow for unusually long labels when room is available.
    if required > width
        maxWidth=limit;
        if isempty(maxWidth) && inColumn, maxWidth=standardWidth; end
        if ~isempty(option(options,'width_mm',[])), maxWidth=width; end
        if ~isempty(maxWidth) && required>maxWidth
            error('ColorMap:WidthConflict', ...
                'This layout at %g pt requires at least %.2f mm; the specified width or limit is %.2f mm.', ...
                fs,ceil(required*100)/100,maxWidth);
        end
        width = required; W = width*ptPerMm;
    end
    frameW = (W-sideSpace)/count;
    % Keep the sampled layouts' natural frame sizes on the starting canvases.
    nominal = 55*ptPerMm;
    if count==1 && ~inColumn, nominal=71*ptPerMm; end
    if compact, nominal=64; end
    if isempty(option(options,'width_mm',[]))
        frameW = min(frameW,max(nominal,minFrame));
    end
    baseH = frameW;
    if count==1 && ~inColumn && strcmp(views(1).p.geometry,'grid'), baseH = frameW*61/71; end
    frameH = max([baseH views.minHeight]);
    top = max([views.top]);
    H = top + frameH + max([views.footer]) + pad;
    left = (W-sideSpace-count*frameW)/2 + pad;
    for k=1:count
        views(k).x = left + views(k).left;
        left = views(k).x + frameW + views(k).right + gutter;
    end
    prefix = option(options,'output_prefix','');
    if ~(ischar(prefix) && isrow(prefix) || isstring(prefix) && isscalar(prefix)) || strlength(prefix)==0
        error('ColorMap:OutputPrefix','Supply a nonempty output filename stem.');
    end
    prefix = char(java.io.File(char(prefix)).getAbsolutePath());
    [folder,stem,ext] = fileparts(prefix);
    if isempty([stem ext]), error('ColorMap:OutputPrefix','The output prefix needs a filename.'); end
    if ~isfolder(folder), mkdir(folder); end
    stage = tempname(folder); mkdir(stage);
    stageCleanup = onCleanup(@() rmdir(stage,'s')); %#ok<NASGU>
    svg = fullfile(stage,'figure.svg'); pdf = fullfile(stage,'figure.pdf'); proof = fullfile(stage,'proof');
    [f,why] = fopen(svg,'wt','n','UTF-8');
    if f<0, error('ColorMap:FileOpen','Cannot write SVG: %s',why); end
    closeFile = onCleanup(@() fclose(f));
    fprintf(f,['<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" ', ...
        'width="%.9fmm" height="%.9fmm" viewBox="0 0 %.9f %.9f" ', ...
        'font-family="Times New Roman" font-size="%.6f" fill="#172429">\n'],width,H/ptPerMm,W,H,fs);
    rectangle(f,0,0,W,H,'#ffffff');
    for k=1:count
        write_panel(f,views(k),k,top,frameW,frameH,fs);
    end
    fprintf(f,'</svg>\n'); clear closeFile
    inkscape = option(options,'inkscape','inkscape');
    if ~isfield(options,'inkscape') && ismac && isfile('/Applications/Inkscape.app/Contents/MacOS/inkscape')
        inkscape = '/Applications/Inkscape.app/Contents/MacOS/inkscape';
    end
    invoke({inkscape,svg,'--export-area-page','--export-type=pdf',['--export-filename=' pdf]});
    invoke({option(options,'pdftoppm','pdftoppm'),'-f','1','-l','1','-singlefile','-r','600','-png',pdf,proof});
    files = {[prefix '.svg'],[prefix '.pdf'],[prefix '_preview.png']};
    publish({svg,pdf,[proof '.png']},files,stage);
    output = struct('svg',files{1},'pdf',files{2},'preview',files{3}, ...
        'width_mm',width,'height_mm',H/ptPerMm);
end

function v = panel_view(p,fs,compact,W,font,frc)
    measure = @(s) advance(font,frc,s);
    keys = {'title','x_label','y_label','color_label'};
    for i=1:numel(keys)
        key = keys{i};
        if isfield(p.display,key) && ~isempty(p.display.(key))
            labels.(key) = math_label(p.display.(key),fs,frc);
        else
            labelFont=font;
            if strcmp(key,'title'), labelFont=font.deriveFont(int32(1),single(fs)); end
            labels.(key) = struct('text',p.(key),'width',advance(labelFont,frc,p.(key)), ...
                'height',fs,'runs',[]);
        end
    end
    if compact
        for ax={'x','y','bar'}
            name = [ax{1} '_ticks']; labelName = [ax{1} '_tick_labels'];
            if p.([name '_auto']) && numel(p.(name))>3
                id = unique(round(linspace(1,numel(p.(name)),3)));
                p.(name) = p.(name)(id); p.(labelName) = p.(labelName)(id);
            end
        end
    end
    xWidths=cellfun(measure,p.x_tick_labels); yWidths=cellfun(measure,p.y_tick_labels);
    bWidths=cellfun(measure,p.bar_tick_labels);
    v.p=p; v.labels=labels;
    v.barW=5.7; v.barGap=10; if compact, v.barW=3.6; v.barGap=4.5; end
    v.yLabelGap = max([0 yWidths(:)']) + 4 + .45*fs;
    v.left = max([max([0 xWidths(:)'])/2, v.yLabelGap + labels.y_label.height*~isempty_label(labels.y_label), 3]);
    barLabelRight = (v.barW+labels.color_label.width)/2;
    v.right = max([v.barGap+v.barW+4+max([0 bWidths(:)']), ...
        v.barGap+barLabelRight,max([0 xWidths(:)'])/2]);
    minW = max([2*fs, tick_span(p.x_ticks,xWidths,1.1), ...
        labels.x_label.width-2*min(v.left,v.right),labels.title.width-v.right]);
    minH = max([2*fs,tick_span(p.y_ticks,fs*ones(size(p.y_ticks)),1.1), ...
        tick_span(p.bar_ticks,fs*ones(size(p.bar_ticks)),1.1),labels.y_label.width]);
    if strcmp(p.geometry,'matrix')
        minW=max(minW,numel(p.x_ticks)*max(xWidths)); % Keep labels inside their own column.
    end
    v.missingTextWidth=measure(p.missing_label)+.5;
    v.hasMissing=any(p.missing(:));
    v.keyText=[p.missing_label ' = missing'];
    if v.hasMissing, minW=max(minW,measure(v.keyText)+fs+4-v.right); end
    v.annW=Inf; v.annH=Inf; v.notes={};
    matrix=strcmp(p.geometry,'matrix');
    % Even one digit per cell cannot fit beyond this bound on the candidate canvas.
    candidate=matrix && ~compact && size(p.values,2)*.4*fs<W;
    if strcmp(p.annotate,'on') || (strcmp(p.annotate,'auto') && candidate)
        v.notes=cell_annotations(p);
        [uniqueText,~,idx]=unique(v.notes(:));
        textWidths=cellfun(measure,uniqueText);
        widths=reshape(textWidths(idx),size(p.values));
        stepX=abs(diff(p.x_edges)); stepY=abs(diff(p.y_edges));
        v.annW=max((max(widths,[],1)+2)./reshape(stepX,1,[]));
        v.annH=(fs+2)/min(stepY);
        if strcmp(p.annotate,'on')
            minW=max(minW,v.annW); minH=max(minH,v.annH);
        end
    end
    v.minWidth=minW; v.minHeight=minH;
    v.titleY=2+labels.title.height;
    barHead=~isempty_label(labels.color_label)*labels.color_label.height;
    titleHead=~isempty_label(labels.title)*(labels.title.height+3);
    v.top=3+titleHead+max(barHead+.6*fs,fs*.55)+2;
    v.xLabelBelow=fs+5+labels.x_label.height;
    v.footer=fs+5+~isempty_label(labels.x_label)*(labels.x_label.height+3)+3;
    if v.hasMissing, v.footer=v.footer+fs+5; end
end

function span=tick_span(pos,widths,gap)
    [pos,order]=sort(reshape(pos,1,[])); widths=reshape(widths(order),1,[]);
    if numel(pos)<2, span=0; return; end
    span=max(((widths(1:end-1)+widths(2:end))/2+gap)./diff(pos));
end

function ok=isempty_label(value)
    ok=isempty(value.text) && isempty(value.runs);
end

function w=advance(font,frc,s)
    if isempty(s), w=0; return; end
    bounds=font.getStringBounds(char(s),frc); w=double(bounds.getWidth());
end

function lab=math_label(atoms,fs,frc)
    % The shared compositor supplies native run baselines and its default subscript correction.
    fig=figure('Visible','off','HandleVisibility','off','Units','points','Position',[20 20 400 250]);
    cleanup=onCleanup(@() close(fig)); %#ok<NASGU>
    ax=axes('Parent',fig,'Units','points','Position',[0 0 400 250],'Visible','off');
    [~,m]=draw_scientific_text(ax,[20 20],atoms,struct('font_size_pt',fs));
    r=m.runs; left=Inf; right=-Inf; top=Inf; bottom=-Inf;
    for k=1:numel(r)
        pos=r(k).rendered_baseline_pt-m.anchor_pt;
        r(k).dx=pos(1); r(k).dy=-pos(2);
        font=java.awt.Font('Times New Roman',2*strcmp(r(k).font_angle,'italic'),1).deriveFont(single(r(k).font_size_pt));
        b=font.getStringBounds(r(k).text,frc);
        left=min(left,r(k).dx); right=max(right,r(k).dx+b.getWidth());
        top=min(top,r(k).dy+b.getY()); bottom=max(bottom,r(k).dy+b.getMaxY());
    end
    for k=1:numel(r), r(k).dx=r(k).dx-left; end
    lab=struct('text','','width',right-left,'height',max(fs,bottom-top),'runs',r);
end

function a=cell_annotations(p)
    if strcmp(p.scale,'numeric')
        a=cellstr(compose(p.value_format,p.values(:)));
        a=strrep(a,'-',char(8722));
    else
        ids=p.category_indices(:); a=repmat({''},numel(ids),1);
        a(ids>0)=p.bar_tick_labels(ids(ids>0));
    end
    a(p.missing(:))={p.missing_label};
    a=reshape(a,size(p.values));
end

function write_panel(f,v,k,y,w,h,fs)
    p=v.p; x=v.x; id=sprintf('panel-%d',k); barX=x+w+v.barGap;
    fprintf(f,'<g id="%s">\n',id);
    draw_label(f,x,v.titleY,v.labels.title,'start',true);
    fprintf(f,'<g id="%s-cells" shape-rendering="crispEdges">\n',id);
    draw_color_map_cells(f,p,x,y,w,h);
    fprintf(f,'</g>\n');
    annotate=~isempty(v.notes) && v.annW<=w+1e-7 && v.annH<=h+1e-7;
    if strcmp(p.geometry,'matrix')
        % Bound grid rules to readable cells so they cannot obscure dense data.
        if min(abs(diff(p.x_edges)))*w>=fs && min(abs(diff(p.y_edges)))*h>=fs
            fprintf(f,'<path fill="none" stroke="white" stroke-width=".4" d="');
            fprintf(f,'M%.6f %.6fv%.6f ',[x+w*p.x_edges(2:end-1);repmat(y,1,numel(p.x_edges)-2);repmat(h,1,numel(p.x_edges)-2)]);
            fprintf(f,'M%.6f %.6fh%.6f ',[repmat(x,1,numel(p.y_edges)-2);y+h*p.y_edges(2:end-1);repmat(w,1,numel(p.y_edges)-2)]);
            fprintf(f,'"/>\n');
        end
    end
    if annotate || (v.hasMissing && strcmp(p.geometry,'matrix'))
        xc=x+w*(p.x_edges(1:end-1)+p.x_edges(2:end))/2;
        yc=y+h*(p.y_edges(1:end-1)+p.y_edges(2:end))/2;
        if annotate
            cells=1:numel(p.values);
        else
            cw=w*abs(diff(p.x_edges)); ch=h*abs(diff(p.y_edges));
            minText=v.missingTextWidth;
            cells=find(p.missing & (ch(:)>=fs) & (reshape(cw,1,[])>=minText));
        end
        for j=reshape(cells,1,[])
            [r,c]=ind2sub(size(p.values),j);
            color=reshape(double(p.rgb(r,c,:)),1,3)/255;
            lin=((color+.055)/1.055).^2.4; small=color<=.04045; lin(small)=color(small)/12.92;
            if lin*[.2126;.7152;.0722]>.179, ink='#101418'; else, ink='#ffffff'; end
            if annotate, s=v.notes{r,c}; else, s=p.missing_label; end
            write_text(f,xc(c),yc(r)+.33*fs,s,'middle',ink);
        end
    end
    frame(f,[id '-frame'],x,y,w,h);
    for i=1:numel(p.x_ticks)
        a=x+w*p.x_ticks(i);
        if strcmp(p.geometry,'grid'), tick(f,a,y+h,a,y+h+1.7); end
        write_text(f,a,y+h+fs+1.2,p.x_tick_labels{i},'middle');
    end
    for i=1:numel(p.y_ticks)
        b=y+h*p.y_ticks(i);
        if strcmp(p.geometry,'grid'), tick(f,x,b,x-1.7,b); end
        write_text(f,x-2.8,b+.32*fs,p.y_tick_labels{i},'end');
    end
    draw_label(f,x+w/2,y+h+v.xLabelBelow,v.labels.x_label,'middle',false);
    fprintf(f,'<g transform="translate(%.7f %.7f) rotate(-90)">', ...
        x-v.yLabelGap,y+h/2);
    draw_label(f,0,0,v.labels.y_label,'middle',false); fprintf(f,'</g>\n');
    if strcmp(p.scale,'categorical')
        n=size(p.bar_colors,1);
        for i=n:-1:1
            by=y+h*(1-i/n);
            rectangle(f,barX,by,v.barW,h/n+min(.5,h/n)*(i>1),hexcolor(p.bar_colors(i,:)));
        end
    else
        fprintf(f,'<defs><linearGradient id="%s-scale" x1="0" y1="1" x2="0" y2="0" color-interpolation="sRGB">\n',id);
        for i=1:numel(p.bar_stops)
            fprintf(f,'<stop offset="%.10f" stop-color="%s"/>\n',p.bar_stops(i),hexcolor(p.bar_colors(i,:)));
        end
        fprintf(f,'</linearGradient></defs>\n');
        rectangle(f,barX,y,v.barW,h,['url(#' id '-scale)']);
    end
    frame(f,[id '-colorbar-frame'],barX,y,v.barW,h);
    draw_label(f,barX+v.barW/2,y-4,v.labels.color_label,'middle',false);
    for i=1:numel(p.bar_ticks)
        yp=y+h*(1-p.bar_ticks(i));
        if strcmp(p.scale,'numeric'), tick(f,barX+v.barW,yp,barX+v.barW+2,yp); end
        write_text(f,barX+v.barW+3.6,yp+.32*fs,p.bar_tick_labels{i},'start');
    end
    if v.hasMissing
        keyY=y+h+v.footer-fs-1;
        rectangle(f,x,keyY,fs,fs,hexcolor(p.missing_color));
        write_text(f,x+fs+3,keyY+.85*fs,v.keyText,'start');
    end
    fprintf(f,'</g>\n');
end

function draw_label(f,x,y,lab,anchor,bold)
    if isempty(lab.runs)
        if bold, fprintf(f,'<g font-weight="bold">'); end
        if ~isempty(lab.text), write_text(f,x,y,lab.text,anchor); end
        if bold, fprintf(f,'</g>\n'); end
        return
    end
    if strcmp(anchor,'middle'), x=x-lab.width/2; end
    for i=1:numel(lab.runs)
        r=lab.runs(i);
        fprintf(f,'<text x="%.8f" y="%.8f" font-size="%.6f" font-style="%s">%s</text>\n', ...
            x+r.dx,y+r.dy,r.font_size_pt,r.font_angle,xml_text(r.text));
    end
end

function write_text(f,x,y,s,anchor,color)
    if nargin<6, color='#172429'; end
    fprintf(f,'<text x="%.7f" y="%.7f" text-anchor="%s" fill="%s">%s</text>\n', ...
        x,y,anchor,color,xml_text(s));
end

function s=xml_text(s)
    s=strrep(strrep(strrep(char(s),'&','&amp;'),'<','&lt;'),'>','&gt;');
end

function s=hexcolor(rgb)
    s=['#' sprintf('%02x',rgb)];
end

function rectangle(f,x,y,w,h,color)
    fprintf(f,'<rect x="%.7f" y="%.7f" width="%.7f" height="%.7f" fill="%s"/>\n',x,y,w,h,color);
end

function frame(f,id,x,y,w,h)
    fprintf(f,'<rect id="%s" x="%.7f" y="%.7f" width="%.7f" height="%.7f" fill="none"/>\n',id,x,y,w,h);
    % The frame stroke is outside the data, including on a dense grid.
    fprintf(f,'<rect x="%.7f" y="%.7f" width="%.7f" height="%.7f" fill="none" stroke="#29373c" stroke-width=".5"/>\n',x-.25,y-.25,w+.5,h+.5);
end

function tick(f,x1,y1,x2,y2)
    fprintf(f,'<path d="M%.7f %.7f L%.7f %.7f" stroke="#29373c" stroke-width=".5"/>\n',x1,y1,x2,y2);
end

function value=option(options,field,otherwiseValue)
    value=otherwiseValue;
    if isfield(options,field) && ~isempty(options.(field)), value=options.(field); end
end

function invoke(args)
    command=java.util.ArrayList();
    for i=1:numel(args), command.add(java.lang.String(char(args{i}))); end
    builder=java.lang.ProcessBuilder(command); builder.redirectErrorStream(true);
    try
        process=builder.start();
    catch failure
        error('ColorMap:ExportTool','Cannot start %s: %s',char(args{1}),failure.message);
    end
    reader=java.util.Scanner(process.getInputStream());
    lines={};
    while reader.hasNextLine()
        lines{end+1}=char(reader.nextLine()); %#ok<AGROW>
    end
    reader.close();
    code=process.waitFor();
    if code~=0, error('ColorMap:ExportFailed','%s exited with status %d: %s',char(args{1}),code,strjoin(lines,newline)); end
end

function publish(sources,targets,stage)
    % Complete all exports first. Restore existing siblings if a move fails.
    lockDir=[targets{1} '.publish-lock'];
    if ~java.io.File(lockDir).mkdir()
        error('ColorMap:OutputBusy','Another export owns the publication lock: %s',lockDir);
    end
    unlock=onCleanup(@() rmdir(lockDir)); %#ok<NASGU>
    old=cell(size(targets)); moved=false(size(targets));
    try
        for i=1:numel(sources)
            listing=dir(sources{i});
            if isempty(listing) || listing.bytes==0, error('ColorMap:EmptyExport','Missing or empty export: %s',sources{i}); end
        end
        for i=1:numel(targets)
            if isfolder(targets{i}), error('ColorMap:BadOutput','Output path is a directory: %s',targets{i}); end
            if isfile(targets{i})
                old{i}=fullfile(stage,sprintf('previous-%d',i));
                movefile(targets{i},old{i});
            end
            movefile(sources{i},targets{i});
            moved(i)=true;
        end
    catch failure
        for i=numel(targets):-1:1
            if moved(i), delete(targets{i}); end
            if ~isempty(old{i}) && isfile(old{i}), movefile(old{i},targets{i}); end
        end
        rethrow(failure)
    end
end
