function draw_color_map_cells(file, panel, x, y, width, height)
%DRAW_COLOR_MAP_CELLS Write opaque, vector color regions on the actual cell edges.
    xe=x+width*reshape(panel.x_edges,1,[]);
    ye=y+height*reshape(panel.y_edges,1,[]);
    rgb=uint32(panel.rgb);
    keys=bitshift(rgb(:,:,1),16)+bitshift(rgb(:,:,2),8)+rgb(:,:,3);
    if xe(1)>xe(end), xe=fliplr(xe); keys=fliplr(keys); end
    if ye(1)>ye(end), ye=fliplr(ye); keys=flipud(keys); end
    [nr,nc]=size(keys);
    % Run boundaries are taken from the original cells; no resampling occurs.
    starts=[true(nr,1),keys(:,2:end)~=keys(:,1:end-1)];
    [col,row]=find(starts.');
    col=col(:); row=row(:);
    n=numel(row);
    last=[col(2:end)-1;nc];
    endRow=[row(1:end-1)~=row(2:end);true];
    last(endRow)=nc;
    colors=reshape(keys(sub2ind([nr nc],row,col)),[],1);
    x0=reshape(xe(col),[],1); x1=reshape(xe(last+1),[],1);
    y0=reshape(ye(row),[],1); y1=reshape(ye(row+1),[],1);

    % Alternating underpaint stops PDF antialiasing from leaking white seams.
    % Each extension stays inside its adjacent run and is subsequently covered
    % up to the true shared boundary. The exterior boundary is never extended.
    firstRun=find([true;endRow(1:end-1)]);
    oddRun=mod((1:n)'-firstRun(row),2)==0;
    oddRow=mod(row,2)==1;
    extend=oddRun & col>1;
    x0(extend)=x0(extend)-min(.65,(x0(extend)-reshape(xe(col(extend)-1),[],1))/2);
    extend=oddRun & last<nc;
    x1(extend)=x1(extend)+min(.65,(reshape(xe(last(extend)+2),[],1)-x1(extend))/2);
    extend=oddRow & row>1;
    y0(extend)=y0(extend)-min(.65,(y0(extend)-reshape(ye(row(extend)-1),[],1))/2);
    extend=oddRow & row<nr;
    y1(extend)=y1(extend)+min(.65,(reshape(ye(row(extend)+2),[],1)-y1(extend))/2);
    layer=2*uint32(~oddRow)+uint32(~oddRun);
    [orderKey,order]=sort(bitshift(layer,24)+colors);
    boundaries=[1;find(diff(double(orderKey))~=0)+1;n+1];
    for g=1:numel(boundaries)-1
        first=boundaries(g); stop=boundaries(g+1)-1;
        for start=first:1024:stop
            ii=order(start:min(start+1023,stop));
            fprintf(file,'<path fill="#%06x" d="',colors(ii(1)));
            coord=[x0(ii),y0(ii),x1(ii),y1(ii),x0(ii)]';
            fprintf(file,'M%.6f %.6fH%.6fV%.6fH%.6fZ',coord);
            fprintf(file,'"/>\n');
        end
    end
end
