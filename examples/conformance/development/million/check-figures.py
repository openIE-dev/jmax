"""Inspect Studio line assets after npm test. Needs Poppler, Pillow and pypdf."""
import math
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

from PIL import Image
from pypdf import PdfReader

def verify(path, kind):
    root = ET.parse(path.with_suffix('.svg')).getroot()
    units = kind == 'units'
    height = 750 if units else 720
    assert root.get('viewBox') == f'0 0 1200 {height}'
    assert root.find('{*}rect').get('fill') == '#ffffff'
    first, last = {'full': (0, 999999), 'zoom': (501115, 501359), 'units': (0, 4)}[kind]
    labels = (['Irregular time', 'Time (s)', 'Voltage', 'a (V)', 'b (V)'] if units else
              ['Transient capture', 'Sample', 'Amplitude', str(first), str(last)])
    labels.append(f'Samples {first} to {last} of {5 if units else 1000000} (zero-based)')
    text = [t.text for t in root.findall('{*}text')]
    assert root.findtext('{*}title') == labels[0]
    assert 'Visible minimum' in root.findtext('{*}desc')
    assert all(s in text for s in labels), (path, text)
    lines = root.findall('{*}polyline')
    assert len(lines) == (2 if units else 1)
    points = [tuple(map(float, p.split(','))) for p in lines[-1].get('points').split()]
    if units:
        assert len(points) == 5 and points[1][0] == points[2][0]
        assert points[1][1] < points[2][1]
        probes = [(119, 154, (0,104,121)), (1138, 643, (130,70,156))]
    else:
        peak = 119 + (1138 - 119) * (501237 - first) / (last - first)
        assert math.dist(min(points, key=lambda p:p[1]), (peak, 124)) < 1e-6
        assert abs(max(p[1] for p in points) - 613) < 1e-6
        probes = [(peak, 124, (0,104,121)), (peak, 300, (0,104,121))]
    pdf = path.with_suffix('.pdf')
    reader = PdfReader(pdf, strict=True)
    page, = reader.pages
    assert list(page.mediabox) == [0, 0, 720, height * .6]
    extracted = page.extract_text().splitlines()
    assert all(s in extracted for s in labels), (path, extracted)
    assert not page.images
    rendered = str(path) + '-render'
    subprocess.run(['pdftoppm', '-scale-to', '1200', '-singlefile', '-png', pdf, rendered], check=True)
    for name, scale in [(rendered+'.png', 1), (path.with_suffix('.png'), 3)]:
        img = Image.open(name).convert('RGB')
        assert img.size == (1200*scale, height*scale)
        if scale == 3:
            img = img.resize((1200,height),Image.Resampling.LANCZOS)
            img.save(str(path)+'-preview.png')
        # White margins on all sides and visible ink in title, labels and footer.
        for bounds in [(0,0,1200,7),(0,0,7,height),(1193,0,1200,height),(0,height-6,1200,height)]:
            assert min(a for a,b in img.crop(bounds).getextrema()) > 240, (name,bounds)
        for bounds in [(116,18,1080,58),(105,height-39,1100,height-9),
                       (500,height-71,760,height-40),(12,120,112,600),(119,70,1010,118)]:
            assert img.crop(bounds).convert('L').getextrema()[0]<160, (name,bounds)
        for x,y,color in probes:
            area=img.crop((round(x)-4,round(y)-4,round(x)+5,round(y)+5))
            assert any(math.dist(pixel,color) < 40 for pixel in area.getdata()), (name,x,y)
    print('Verified physical exports',path,len(points),'vertices',flush=True)

for width in (390, 1350):
    for name in ('full','zoom','units'):
        verify(Path(f'publication-{width}-{name}'), name)
