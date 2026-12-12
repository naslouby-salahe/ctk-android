import sys, re
from lxml import html
t = html.parse(sys.argv[1]).getroot()
for bad in t.xpath('//script|//style|//noscript'): bad.getparent().remove(bad)
for a in t.xpath('//a[@href]'):
    h=a.get('href'); a.tail=(' ['+h+']'+(a.tail or '')) if h and not h.startswith('#') and a.text_content().strip() else a.tail
txt = t.text_content()
txt = re.sub(r'[ \t]+',' ',txt); txt=re.sub(r'\n\s*\n+','\n',txt)
print(txt)
