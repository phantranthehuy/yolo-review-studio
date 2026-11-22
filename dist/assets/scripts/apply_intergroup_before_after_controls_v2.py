#!/usr/bin/env python3
"""Patch independent box/label visibility for YOLO Review Studio intergroup viewer.

v2 does NOT edit src/template.html or depend on the igCanvasGrid markup.
The toolbar is inserted next to the intergroup canvases at runtime.
Usage (from repository root):
  python3 src/scripts/apply_intergroup_before_after_controls_v2.py . --check
  python3 src/scripts/apply_intergroup_before_after_controls_v2.py .
"""
from __future__ import annotations
import argparse
from pathlib import Path
import re
import subprocess
import sys
import json
import shutil

VERSION = 'IG_VISIBILITY_V2'

JS_STATE = '''// IG_VISIBILITY_V2: each annotation layer can hide its box and its caption independently.
const igVisibility={baseline:{boxes:true,labels:true},source:{boxes:true,labels:true}};
'''

JS_DRAW_BOX = '''function drawnBox(ctx,b,W,H,color,dashed,visibility,scale){
  if(!visibility.boxes&&!visibility.labels)return;
  const [x1,y1,x2,y2]=corners(b),inv=1/Math.max(scale,1e-6);
  ctx.save();
  if(visibility.boxes){
    ctx.strokeStyle=color;ctx.lineWidth=1.8*inv;
    ctx.setLineDash(dashed?[6*inv,4*inv]:[]);
    ctx.strokeRect(x1*W,y1*H,(x2-x1)*W,(y2-y1)*H);
    ctx.setLineDash([]);
  }
  if(visibility.labels){
    const caption=(dashed?'S':'BL')+b.line+' · '+(NAMES[b.c]||('class '+b.c));
    ctx.font='700 '+(12*inv)+'px system-ui';
    const pad=5*inv,labelHeight=18*inv;
    const tw=ctx.measureText(caption).width+pad*2;
    const px=Math.max(0,Math.min(Math.max(0,W-tw),x1*W));
    const py=Math.min(H,Math.max(labelHeight,y1*H));
    ctx.fillStyle=color;ctx.fillRect(px,py-labelHeight,tw,labelHeight);
    ctx.fillStyle='#ffffff';ctx.textBaseline='alphabetic';
    ctx.fillText(caption,px+pad,py-4*inv);
  }
  ctx.restore();
}'''

JS_PAINT = '''  if(role!=='source'&&(igVisibility.baseline.boxes||igVisibility.baseline.labels))
    currentBase.forEach(b=>drawnBox(ctx,b,im.naturalWidth,im.naturalHeight,'#03a58f',false,igVisibility.baseline,s));
  if(role!=='baseline'&&(igVisibility.source.boxes||igVisibility.source.labels))
    currentSource.forEach(b=>drawnBox(ctx,b,im.naturalWidth,im.naturalHeight,'#ee8a3d',true,igVisibility.source,s));
  ctx.restore();}'''

JS_DRAW = '''function draw(){
  const split=IG.view==='split';
  $('igCanvasSecondary').hidden=!split;
  const titles=$('igCompareTitles');if(titles)titles.hidden=!split;
  $('igCanvasPrimary').setAttribute('aria-label',split?'Ảnh trước: baseline':'Ảnh chồng baseline và nhãn đã sửa');
  for(const [id,role] of [['igCanvasPrimary',split?'baseline':'both'],['igCanvasSecondary','source']]){
    const c=$(id);if(c.hidden)continue;
    const {ctx,w,h}=canvasProjection(c);paint(ctx,w,h,role);
  }
}'''

HTML = '''<div class="igVisibilityToolbar" role="group" aria-label="Tùy chọn hiển thị nhãn trước và sau">
  <fieldset class="igVisibilityGroup igVisibilityBefore">
    <legend><span class="igVisibilityDot igVisibilityDotBefore"></span> Trước · Baseline</legend>
    <label for="igBaseBoxes"><input type="checkbox" id="igBaseBoxes" checked> Hiện bounding box</label>
    <label for="igBaseLabels"><input type="checkbox" id="igBaseLabels" checked> Hiện tên nhãn</label>
  </fieldset>
  <fieldset class="igVisibilityGroup igVisibilityAfter">
    <legend><span class="igVisibilityDot igVisibilityDotAfter"></span> Sau · Nhãn đã sửa nhóm nguồn</legend>
    <label for="igSourceBoxes"><input type="checkbox" id="igSourceBoxes" checked> Hiện bounding box</label>
    <label for="igSourceLabels"><input type="checkbox" id="igSourceLabels" checked> Hiện tên nhãn</label>
  </fieldset>
</div>
<div id="igCompareTitles" class="igCompareTitles" hidden>
  <strong>Trước · Baseline</strong><strong>Sau · Nhãn đã sửa nhóm nguồn</strong>
</div>'''

JS_CONTROLS = '''// IG_VISIBILITY_V2: create controls at runtime, independent from template.html formatting.
const igPrimaryCanvas=$('igCanvasPrimary');
if(!igPrimaryCanvas)throw Error('Không thấy canvas kiểm chéo liên nhóm (igCanvasPrimary).');
const igCanvasContainer=igPrimaryCanvas.closest('.igCanvasGrid')||igPrimaryCanvas.parentElement;
if(!igCanvasContainer)throw Error('Không thấy khung chứa canvas kiểm chéo liên nhóm.');
if(!$('igBaseBoxes'))igCanvasContainer.insertAdjacentHTML('beforebegin',__HTML__);
for(const [id,layer,property] of [
  ['igBaseBoxes','baseline','boxes'],['igBaseLabels','baseline','labels'],
  ['igSourceBoxes','source','boxes'],['igSourceLabels','source','labels']
]){
  const input=$(id);
  if(!input)throw Error('Thiếu công tắc hiển thị kiểm giữa nhóm: '+id);
  input.checked=igVisibility[layer][property];
  input.addEventListener('change',()=>{igVisibility[layer][property]=input.checked;draw();});
}
'''.replace('__HTML__', json.dumps(HTML,ensure_ascii=False))

CSS = '''
/* IG_VISIBILITY_V2: intergroup independent annotation controls. */
.igVisibilityToolbar{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:12px 0 10px;min-width:0}
.igVisibilityGroup{min-width:0;display:flex;flex-wrap:wrap;column-gap:20px;row-gap:8px;align-items:center;margin:0;padding:12px 14px 13px;border:1px solid var(--line,#4b6671);background:var(--panel2,rgba(90,140,155,.07));border-radius:12px;color:inherit}
.igVisibilityGroup legend{padding:0 7px;font-size:13px;font-weight:750;color:inherit}
.igVisibilityDot{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px}
.igVisibilityDotBefore{background:#03a58f}.igVisibilityDotAfter{background:#ee8a3d}
.igVisibilityGroup label{display:inline-flex;flex-direction:row;align-items:center;gap:9px;min-height:30px;margin:0;color:inherit;font-size:13px;line-height:1.4;cursor:pointer;user-select:none}
.igVisibilityGroup input[type=checkbox]{appearance:auto!important;flex:none!important;width:17px!important;height:17px!important;min-height:0!important;margin:0!important;accent-color:#168b96;cursor:pointer}
.igVisibilityGroup input:focus-visible{outline:2px solid #3198ae;outline-offset:3px}
.igCompareTitles{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:10px 0 5px;color:inherit}
.igCompareTitles[hidden]{display:none!important}.igCompareTitles strong{font-size:12px;letter-spacing:.015em}
@media(max-width:720px){.igVisibilityToolbar{grid-template-columns:minmax(0,1fr)}.igVisibilityGroup{padding:10px 12px}.igCompareTitles strong{font-size:11px}}
'''

def replace_one(s, old, new, label):
    count=s.count(old)
    if count!=1:
        raise ValueError(f'{label}: cần 1 mốc, tìm thấy {count}; hãy gửi nội dung file src/scripts/v419IntergroupReview.js nếu vẫn lỗi')
    return s.replace(old,new,1)

def modify_js(s):
    s=replace_one(s,'const el=(tag,text,cls)=>',JS_STATE+'const el=(tag,text,cls)=>','JS khai báo el')
    # Old draw-box implementation is a one-line function in the public repository.
    pattern=r'function drawnBox\(ctx,b,W,H,color,dashed,selected=false\)\{[^\n]*\}'
    matches=list(re.finditer(pattern,s))
    if len(matches)!=1:
        raise ValueError(f'JS drawnBox: cần 1 hàm, tìm thấy {len(matches)}')
    m=matches[0]
    s=s[:m.start()]+JS_DRAW_BOX+s[m.end():]
    old_paint=("  if(role!=='source')currentBase.forEach(b=>drawnBox(ctx,b,im.naturalWidth,im.naturalHeight,'#03a58f',false));\n"
               "  if(role!=='baseline')currentSource.forEach(b=>drawnBox(ctx,b,im.naturalWidth,im.naturalHeight,'#ee8a3d',true));ctx.restore();}")
    s=replace_one(s,old_paint,JS_PAINT,'JS paint')
    old_draw=("function draw(){const view=IG.view,split=view==='split';$('igCanvasSecondary').hidden=!split;"
              "$('igCanvasPrimary').setAttribute('aria-label',split?'Ảnh với baseline':'Ảnh chồng baseline và nhãn nhóm nguồn');"
              "for(const [id,role] of [['igCanvasPrimary',split?'baseline':'both'],['igCanvasSecondary','source']])"
              "{const c=$(id);if(c.hidden)continue;const {ctx,w,h}=canvasProjection(c);paint(ctx,w,h,role);}}")
    s=replace_one(s,old_draw,JS_DRAW,'JS draw')
    switch="$('igView').onchange=e=>{IG.view=e.target.value;draw();};"
    s=replace_one(s,switch,switch+'\n'+JS_CONTROLS,'JS igView')
    return s

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('repository',nargs='?',default='.')
    p.add_argument('--check',action='store_true')
    p.add_argument('--no-build',action='store_true')
    args=p.parse_args()
    root=Path(args.repository).expanduser().resolve()
    js=root/'src/scripts/v419IntergroupReview.js'
    css=root/'src/styles/v419WorkflowAndIntergroup.css'
    if not js.is_file() or not css.is_file():
        print('Thiếu file JS/CSS trong repository. Hãy chạy lệnh từ thư mục gốc yolo-review-studio.',file=sys.stderr)
        return 1
    original_js=js.read_text(encoding='utf-8')
    # Compatibility with the newer V3 already present in this repository.
    # V2 matches the *old* drawnBox signature; applying it twice is invalid.
    if 'IG_VISIBILITY_V3' in original_js:
        asset=root/'assets/scripts/v419IntergroupReview.js'
        dist_asset=root/'dist/assets/scripts/v419IntergroupReview.js'
        synced=all(f.is_file() and f.read_bytes()==js.read_bytes() for f in (asset,dist_asset))
        if args.check:
            print('OK: Đã có V3, không cần vá V2. '+'Assets đã đồng bộ.' if synced else
                  'OK: Đã có V3, nhưng assets chưa đồng bộ. Chạy python3 tools/build.py.')
            return 0
        if not args.no_build:
            build=root/'tools/build.py'
            if not build.is_file():
                print('Không thấy tools/build.py; cần đồng bộ assets thủ công.',file=sys.stderr)
                return 1
            subprocess.run([sys.executable,str(build)],cwd=root,check=True)
            print('Đã đồng bộ V3 vào assets/, dist/ và các trang HTML; không vá chồng.')
        else:
            print('Đã có V3. --no-build: không thay đổi file nào.')
        return 0
    original_css=css.read_text(encoding='utf-8')
    already_js=VERSION in original_js
    already_css=VERSION in original_css
    if already_js or already_css:
        if not (already_js and already_css):
            print('Bản vá chỉ xuất hiện trong một file; chưa sửa gì để tránh ghi đè.',file=sys.stderr)
            return 1
        print('Bản vá v2 đã được áp dụng trước đó.')
        return 0
    try:
        updated_js=modify_js(original_js)
    except ValueError as e:
        print('Không sửa file nào:',e,file=sys.stderr)
        return 1
    if args.check:
        print('OK: JS/CSS tương thích. Không cần sửa template.html. Có thể chạy lệnh áp dụng.')
        return 0
    # Keep copy of original JS and CSS for easy reversal; do not overwrite existing backups.
    for f in (js,css):
        bak=f.with_suffix(f.suffix+'.ig-original.bak')
        if not bak.exists():shutil.copy2(f,bak)
    js.write_text(updated_js,encoding='utf-8')
    css.write_text(original_css+CSS,encoding='utf-8')
    print('Đã cập nhật:',js.relative_to(root),css.relative_to(root))
    print('Đã lưu backup .ig-original.bak cạnh mỗi file.')
    if not args.no_build:
        build=root/'tools/build.py'
        if not build.is_file():
            print('Không tìm thấy tools/build.py; cần build thủ công.',file=sys.stderr)
            return 1
        try:
            subprocess.run([sys.executable,str(build)],cwd=root,check=True)
        except subprocess.CalledProcessError as e:
            print(f'Build lỗi ({e.returncode}); nguồn và bản backup vẫn được giữ để kiểm tra.',file=sys.stderr)
            return 1
    print('HOÀN THÀNH: 4 công tắc bật/tắt box/nhãn cho Trước và Sau; không sửa dữ liệu YOLO.')
    return 0

if __name__=='__main__':raise SystemExit(main())
