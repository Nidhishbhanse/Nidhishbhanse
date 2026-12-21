"""Render the SVG animation as real, one-pass GIF frames for GitHub."""
import copy,os,re,shutil,subprocess,tempfile,xml.etree.ElementTree as ET
from pathlib import Path
import sys

# Isolate the native fallback in a child process with the same fontconfig.
if sys.argv[1:2] == ['--rsvg']:
    from ctypes import CDLL, c_void_p, c_char_p, c_int
    svg_lib = CDLL('librsvg-2.so.2')
    pix_lib = CDLL('libgdk_pixbuf-2.0.so.0')
    load = svg_lib.rsvg_handle_new_from_file
    load.argtypes, load.restype = [c_char_p, c_void_p], c_void_p
    raster = svg_lib.rsvg_handle_get_pixbuf
    raster.argtypes, raster.restype = [c_void_p], c_void_p
    save = pix_lib.gdk_pixbuf_savev
    save.argtypes = [c_void_p, c_char_p, c_char_p, c_void_p, c_void_p, c_void_p]
    save.restype = c_int
    handle = load(os.fsencode(sys.argv[2]), None)
    pixels = handle and raster(handle)
    if not pixels or not save(pixels, os.fsencode(sys.argv[3]), b'png', None, None, None):
        raise RuntimeError('librsvg failed to export ' + sys.argv[2])
    sys.exit(0)

use_inkscape = bool(shutil.which('inkscape'))

def export_frame(svg, img, env):
    global use_inkscape
    if use_inkscape:
        try:
            subprocess.run(['inkscape', str(svg), '--export-filename='+str(img)],
                           env=env, check=True, timeout=45, stdout=subprocess.DEVNULL)
            if img.is_file() and img.stat().st_size:
                return
        except (subprocess.SubprocessError, OSError) as error:
            print(error, flush=True)
        print('::warning::Inkscape failed. Switching to librsvg for remaining frames.', flush=True)
        use_inkscape = False
    subprocess.run([sys.executable, __file__, '--rsvg', str(svg), str(img)],
                   env=env, check=True, timeout=45)

root=Path(__file__).resolve().parents[1]
ns='http://www.w3.org/2000/svg'
ET.register_namespace('',ns);ET.register_namespace('xlink','http://www.w3.org/1999/xlink')
magick=shutil.which('magick') or shutil.which('convert')
if not magick: raise RuntimeError('ImageMagick required')
pat=re.compile(r'animation:(write|settle|drop|pop)\s+([.\d]+)s(?:\s+steps\([^)]*\))?(?:\s+([.\d]+)s)?\s+both')
def render(name,env,work):
    tree=ET.parse(root/'assets'/f'{name}.svg')
    orig=tree.getroot()
    # Use installed copies of the supplied fonts in the rasterizer.
    for el in orig.findall('{'+ns+'}style'):orig.remove(el)
    orig.set('font-family','Monaspace Neon')
    for el in orig.iter('{'+ns+'}text'):
        el.set('letter-spacing','-.5')
        if 'font-family:' in el.get('style',''):
            el.set('style',re.sub('font-family:[^;]+','font-family:Monaspace Neon',el.get('style')))
    folder=work/name;folder.mkdir()
    duration=2.75 if name in ('profile','activity') else 2.0
    times=[i/9 for i in range(int(duration*9)+1)]+[10]
    pngs=[]
    for i,t in enumerate(times):
        doc=copy.deepcopy(orig)
        for el in doc.iter():
            style=el.get('style','')
            m=pat.search(style)
            if not m: continue
            kind,seconds,delay=m.groups()
            q=max(0,min(1,(t-float(delay or 0))/float(seconds)))
            el.set('style',pat.sub('',style).strip('; '))
            if kind=='write':
                node=el.find('{'+ns+'}text')
                if node is None:continue
                value=node.text or ''
                # Leave the full line readable underneath the typing highlight.
                if q==0:el.set('opacity','.62')
                elif q<1:
                    ghost=copy.deepcopy(node)
                    ghost.set('opacity','.62')
                    el.insert(0,ghost)
                    n=max(1,int(len(value)*q));node.text=value[:n]
                    if node.get('textLength'): node.set('textLength',str(float(node.get('textLength'))*n/len(value)))
            elif kind=='settle':
                el.set('opacity',str(.58+.42*max(0,min(1,(q-.30)*2.8))))
                if .30<q<.8:el.set('transform',f'translate({(-1)**i*3} 0)')
            elif kind=='drop':
                el.set('opacity',str(min(1,q*5,(1-q)*5)*.8))
                el.set('transform',f'translate(0 {-175+339*q:.1f})')
            elif kind=='pop':
                if name=='activity':
                    el.set('opacity',str(.82+.18*q))
                    continue
                el.set('opacity',str(.60+.40*q))
                if q<1:el.set('transform',f'translate(0 {6*(1-q):.1f})')
        svg=folder/'frame.svg';img=folder/f'{i:03}.png'
        ET.ElementTree(doc).write(svg,encoding='unicode')
        export_frame(svg,img,env)
        pngs.append(img)
    out=root/'assets'/f'{name}.gif'
    # A paused viewer always gets the complete poster. Play once and settle.
    subprocess.run([magick,'-delay','35',str(pngs[-1]),'-delay','11',*map(str,pngs[:-1]),'-delay','800',str(pngs[-1]),'-loop','1','-layers','Optimize',str(out)],check=True)
    print(name,out.stat().st_size,flush=True)
with tempfile.TemporaryDirectory() as tmp:
    work=Path(tmp);fonts=work/'fonts';fonts.mkdir()
    for file in ('neon.otf','neon-bold.otf'):shutil.copy(root/'source'/file,fonts/file)
    config=work/'fonts.conf';config.write_text(f'<fontconfig><include>/etc/fonts/fonts.conf</include><dir>{fonts}</dir><cachedir>{work}/cache</cachedir></fontconfig>')
    env={**os.environ,'FONTCONFIG_FILE':str(config)}
    subprocess.run(['fc-cache','-f'],env=env,check=True,stdout=subprocess.DEVNULL)
    env.update(OMP_NUM_THREADS='1', INKSCAPE_PROFILE_DIR=str(work/'inkscape'))
    for name in sys.argv[1:] or ['profile','project0','project1','tools','research','learning','activity']:
        render(name,env,work)
