import arcpy
import os, csv, re, zipfile, datetime, uuid, html
from collections import Counter, defaultdict
import xml.etree.ElementTree as ET

COLORS = {'outstanding':'00ffff','signed & submitted':'00b000','expro & submitted':'00b000','expropriation & submitted':'00b000','signed (memo)':'00b000','signed (qa)':'00b000','cancelled':'0000ff','information purposes only':'0000ff','cancelled - ptr':'0000ff','onhold':'ff6600'} # KML BBGGRR
CONFLICT_COLOR = 'ea3393'
def norm(v):
    return str(v if v is not None else '').strip().casefold()

def norm_header(value):
    value = str(value or "").strip().casefold()
    value = re.sub(r"[^a-z0-9]", "", value)

    aliases = {
        "acquname": "acqname",
        "acquisitionname": "acqname",
        "acqname": "acqname"
    }

    return aliases.get(value, value)

def read_table(path, sheet):
    if path.lower().endswith('.csv'):
        try:
            with open(path, encoding='utf-8-sig', newline='') as f: rows=list(csv.reader(f))
        except UnicodeDecodeError:
            with open(path, encoding='cp1252', newline='') as f: rows=list(csv.reader(f))
    else:
        from openpyxl import load_workbook
        w=load_workbook(path, read_only=True, data_only=True)
        try: rows=list(w[sheet or w.sheetnames[0]].values)
        finally: w.close()
    if not rows: raise ValueError('Input table is empty')
    headers=[str(x or '').strip() for x in rows[0]]
    if any(not h for h in headers) or len(set(map(norm,headers)))!=len(headers): raise ValueError('Headers must be nonblank and unique')
    return headers, [(i,dict(zip(headers,r))) for i,r in enumerate(rows[1:],2) if any(v is not None and str(v).strip() for v in r)]

def report(path, headers, records, counts, conflict_keys, tk,
           kmz_placemarks, kmz_features, kmz_polygons):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    from openpyxl.chart import BarChart, Reference
    from openpyxl.utils import get_column_letter
    w=Workbook(); d=w.active; d.title='Dashboard'
    matched=sum(r[2]>0 for r in records); total=len(records)
    single_matches = sum(r[2] == 1 for r in records)
    spatial_splits = sum(r[2] > 1 for r in records)
    duplicate_rows = sum(bool(r[3]) for r in records)
    for row in [('Metric','Value'),('Input rows',total),('Matched rows',matched),('Unmatched rows',total-matched),('Match rate',matched/total if total else 0),('Shapefile feature records',sum(r[2] for r in records)),('Unknown status rows',sum(r[4] for r in records))]: d.append(row)
    d['B5'].number_format='0.00%'; chart=BarChart(); chart.title='Matching results'; chart.add_data(Reference(d,min_col=2,min_row=3,max_row=4)); chart.set_categories(Reference(d,min_col=1,min_row=3,max_row=4)); d.add_chart(chart,'D2')
    d.append(['Single-feature records', single_matches])
    d.append(['Spatial split records', spatial_splits])
    d.append(['Duplicate input rows', duplicate_rows])
    d.append(['KMZ placemarks', kmz_placemarks])
    d.append(['KMZ spatial features', kmz_features])
    d.append(['KMZ polygons', kmz_polygons])

    d.append(['Conflicting acquisitions', len(conflict_keys)])

    conflict_rows = sum(
        norm(r[1].get(tk)) in conflict_keys
        for r in records
    )

    d.append(['Rows affected by conflicts', conflict_rows])

 
    for title, pred in [
        ('All Records', lambda r: True),
        ('Matched Records', lambda r: r[2] > 0),
        ('Unmatched Records', lambda r: r[2] == 0),
        ('Duplicate Records', lambda r: bool(r[3])),
        ('Split Acquisitions', lambda r: r[2] > 1),
        ('Status Conflicts', lambda r: norm(r[1].get(tk)) in conflict_keys),
        ('Status Warnings', lambda r: r[4])
    ]:

        s=w.create_sheet(title); s.append(['Source row']+headers+['Geometry matches','Duplicate flag','Unknown status','Match result'])
        for r in records:
            if not pred(r): continue
            i, data, n, dup, unknown=r
            s.append([i]+[data.get(h) for h in headers]+[n,dup,unknown,'MATCHED' if n else 'NOT MATCHED'])
            if not n:
                for c in s[s.max_row]: c.fill=PatternFill('solid',fgColor='FFC7CE')
    s=w.create_sheet('Status Summary'); s.append(['Status','Input rows','Matched rows','Shapefile feature records'])
    for status, vals in sorted(counts.items()): s.append([status,*vals])
    for s in w:
        s.freeze_panes='A2'; s.auto_filter.ref=s.dimensions
        for c in s[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='17365D')
        for col in s.columns:
            for c in col:
                if c.data_type=='f': c.data_type='s'
            s.column_dimensions[get_column_letter(col[0].column)].width=min(65,max(14,max(len(str(c.value or '')) for c in col)+2))
    w.save(path)

class Toolbox:
    def __init__(self):
         self.label = "Land Acquisition Tools V2";  self.alias = "landacquisitionv2";  self.tools = [MatchAcquisitions]

class MatchAcquisitions:
    def __init__(self):
        self.label='Match Acquisitions and Export KMZ'; self.description='Match table rows to acquisition polygons and export QA reports and outline-only KMZ.'; self.canRunInBackground=False
    def getParameterInfo(self):
        specs=[('Input Excel or CSV','table','DEFile','Required'),('Acquisition polygons','features','DEFeatureClass','Required'),('Table matching field','table_key','GPString','Required'),('Spatial matching field','spatial_key','Field','Required'),('Status field','status','GPString','Required'),('Output folder','output','DEFolder','Required'),('Excel worksheet (blank = first)','sheet','GPString','Optional')]
        p=[arcpy.Parameter(displayName=a,name=b,datatype=c,parameterType=d,direction='Input') for a,b,c,d in specs]
        p[0].filter.list=['csv','xlsx']; p[3].parameterDependencies=[p[1].name]; p[3].filter.list=['Text']; p[2].value='Acqu_Name'; p[3].value='ACQ_NAME'; p[4].value='Status'; return p
    def isLicensed(self): return True
    def updateParameters(self, p):

        if p[0].valueAsText:

            table = p[0].valueAsText
            sheet = p[6].valueAsText

            try:
                headers, _ = read_table(table, sheet)

                # Populate available column names
                p[2].filter.list = headers
                p[4].filter.list = headers

                # Normalise column names
                lookup = {
                    norm_header(h): h for h in headers
                }

                # Automatically select acquisition field
                if p[2].valueAsText not in headers:
                    p[2].value = lookup.get("acqname")

                # Automatically select status field
                if p[4].valueAsText not in headers:
                    p[4].value = lookup.get("status")

            except Exception:
                p[2].filter.list = []
                p[4].filter.list = []

        else:
            p[2].filter.list = []
            p[4].filter.list = []

        return
    def updateMessages(self,p): return
    def execute(self,p,messages):
        from openpyxl import Workbook
        table,features,tk,sk,sf,out,sheet=[x.valueAsText for x in p]
        headers, rows=read_table(table,sheet)
        lookup = {}

        for h in headers:
          key = norm_header(h)

          if key in lookup:
              raise ValueError(
                  f"Ambiguous column names: {lookup[key]} and {h}"
              )

          lookup[key] = h

        tk = lookup.get(norm_header(tk or "Acqu_Name"))
        sf = lookup.get(norm_header(sf or "Status"))

        if not tk or not sf:
          raise ValueError(
              f"Matching or status column not found. "
              f"Available columns: {headers}"
          )
        desc=arcpy.Describe(features)
        if desc.shapeType!='Polygon' or desc.spatialReference.name=='Unknown': raise ValueError('Input must be polygons with a defined coordinate system')
        run=os.path.join(out,re.sub(r'[^A-Za-z0-9_-]','_',os.path.splitext(os.path.basename(table))[0])+'_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')+'_'+uuid.uuid4().hex[:6]); os.makedirs(run)

        keys=Counter(norm(d.get(tk)) for _,d in rows if norm(d.get(tk)))

        # Detect conflicting acquisition statuses
        status_by_key = defaultdict(set)

        for _, data in rows:
            key = norm(data.get(tk))
            status = norm(data.get(sf))

            if key:
                status_by_key[key].add(status)

        conflict_keys = {
            key for key, statuses in status_by_key.items()
            if len(statuses) > 1
        }

        if conflict_keys:
            arcpy.AddWarning(
                f"Status conflicts detected in {len(conflict_keys)} acquisition(s)."
            )

        spatial=defaultdict(list)
   
        with arcpy.da.SearchCursor(features,[sk,'SHAPE@']) as cur:
            for key,geom in cur:
                k=norm(key)
                if k in keys and geom and geom.pointCount: spatial[k].append(geom)
        shp=os.path.join(run,'Matched.shp'); arcpy.management.CreateFeatureclass(run,'Matched.shp','POLYGON',spatial_reference=desc.spatialReference)
        fields=['ACQ_NAME','PROPERTY','PORTION','OWNER','STATUS']; source=[tk,lookup.get('property'),lookup.get('portion'),lookup.get('owner'),sf]
        for f in fields: arcpy.management.AddField(shp,f,'TEXT',field_length=254)
        arcpy.management.AddField(shp,'SRC_ROW','LONG')
        ns='http://www.opengis.net/kml/2.2'; ET.register_namespace('',ns)
        def node(parent,tag,text=None,**attrs):
            e=ET.SubElement(parent,'{'+ns+'}'+tag,attrs); e.text=None if text is None else str(text); return e
        root=ET.Element('{'+ns+'}kml'); doc=node(root,'Document'); node(doc,'name',os.path.basename(table))
        for color in set(COLORS.values())|{'808080', CONFLICT_COLOR}:
            st=node(doc,'Style',id='c'+color); line=node(st,'LineStyle'); node(line,'color','ff'+color); node(line,'width',3); poly=node(st,'PolyStyle'); node(poly,'fill',0); node(poly,'outline',1)
        wgs=arcpy.SpatialReference(4326); transforms=arcpy.ListTransformations(desc.spatialReference,wgs,desc.extent); transform=transforms[0] if transforms else None
        if transform: arcpy.AddMessage('KMZ geographic transformation: '+transform)
        records=[]; counts=defaultdict(lambda:[0,0,0]); folders={}
        exported_conflicts = set()
        kmz_placemarks = 0
        kmz_features = 0
        kmz_polygons = 0

        with arcpy.da.InsertCursor(shp,['SHAPE@']+fields+['SRC_ROW']) as ins:
            for i,data in rows:
                k=norm(data.get(tk)); geoms=spatial.get(k,[]); status=str(data.get(sf) or '').strip(); color=COLORS.get(norm(status),'808080'); unknown=norm(status) not in COLORS
                dup = 'TABLE' if k and keys[k] > 1 else ''
                records.append((i,data,len(geoms),dup,unknown)); c=counts[status or '(blank)']; c[0]+=1; c[1]+=bool(geoms); c[2]+=len(geoms)
                vals=[str(data.get(h) if h and data.get(h) is not None else '') for h in source]

                if not geoms:
                    continue

                if k in conflict_keys:
                    if k in exported_conflicts:
                        for geom in geoms:
                            ins.insertRow([geom] + [v[:254] for v in vals] + [i])
                        continue

                    exported_conflicts.add(k)
                    folder_name = 'Status Conflicts'
                    color = CONFLICT_COLOR
                else:
                    folder_name = status

                if folder_name not in folders:
                    folders[folder_name] = node(doc, 'Folder')
                    node(folders[folder_name], 'name', folder_name or '(blank)')

                pm = node(folders[folder_name], 'Placemark')
                kmz_placemarks += 1
                node(pm, 'name', vals[0])
                node(pm, 'styleUrl', '#c' + color)

              
                popup_vals = vals.copy()

                if k in conflict_keys:
                    conflicting_statuses = sorted({
                        str(d.get(sf) or '').strip() or '(blank)'
                        for _, d in rows
                        if norm(d.get(tk)) == k
                    })

                    popup_vals[4] = (
                        'STATUS CONFLICT: ' +
                        ' | '.join(conflicting_statuses)
                    )

                node(pm, 'description', '<table>' + ''.join(
                    '<tr><th>' + html.escape(f) + '</th><td>' +
                    html.escape(v) + '</td></tr>'
                    for f, v in zip(fields, popup_vals)
                ) + '</table>')
  

                multi = node(pm, 'MultiGeometry')
                kmz_features += len(geoms)

                for geom in geoms:
                    ins.insertRow([geom] + [v[:254] for v in vals] + [i])

                    g = geom.projectAs(wgs, transform) if transform else geom.projectAs(wgs)


                    for part in g:
                        rings=[]; ring=[]
                        for pt in part:
                            if pt is None:
                                if ring: rings.append(ring); ring=[]
                            else: ring.append((pt.X,pt.Y))
                        if ring: rings.append(ring)
                        if not rings: continue
                        pol=node(multi,'Polygon'); node(pol,'tessellate',1)
                        kmz_polygons += 1

                        for j,r in enumerate(rings):
                            if r[0]!=r[-1]: r.append(r[0])
                            boundary=node(pol,'outerBoundaryIs' if j==0 else 'innerBoundaryIs'); lr=node(boundary,'LinearRing'); node(lr,'coordinates',' '.join(f'{x:.10f},{y:.10f},0' for x,y in r))
        with zipfile.ZipFile(os.path.join(run,'Acquisitions.kmz'),'w',zipfile.ZIP_DEFLATED) as z: z.writestr('doc.kml',ET.tostring(root,encoding='utf-8',xml_declaration=True))
        report(
            os.path.join(run, 'Matching_Report.xlsx'),
            headers,
            records,
            counts,
            conflict_keys,
            tk,
            kmz_placemarks,
            kmz_features,
            kmz_polygons
        )
        with open(os.path.join(run,'Unmatched.csv'),'w',encoding='utf-8-sig',newline='') as f:
            writer=csv.writer(f); writer.writerow(['Source row']+headers)
            for i,data,n,dup,unknown in records:
                if not n: writer.writerow([i]+[data.get(h) for h in headers])
        arcpy.AddMessage(f"Input rows: {len(records)}")
        arcpy.AddMessage(f"Matched rows: {sum(r[2] > 0 for r in records)}")
        arcpy.AddMessage(f"Unmatched rows: {sum(r[2] == 0 for r in records)}")
        arcpy.AddMessage(f"Shapefile feature records: {sum(r[2] for r in records)}")
        arcpy.AddMessage(f"KMZ placemarks: {kmz_placemarks}")
        arcpy.AddMessage(f"KMZ spatial features: {kmz_features}")
        arcpy.AddMessage(f"KMZ polygons: {kmz_polygons}")
        if any(r[2]==0 for r in records): arcpy.AddWarning('Unmatched records found; see Excel report.')
        if any(r[3] for r in records): arcpy.AddWarning('Duplicate keys found; see Duplicate Records sheet.')
        if any(r[4] for r in records): arcpy.AddWarning('Unknown statuses found; grey outlines used.')
        arcpy.AddMessage('Outputs: '+run)
