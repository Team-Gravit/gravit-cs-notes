"""블라인드 비교 페이지용 최소 마크다운 → HTML 변환."""
import html, re

def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'`([^`]+)`', lambda m: f'<code>{m.group(1)}</code>', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    return t

def md2html(md):
    out, L, i = [], md.splitlines(), 0
    while i < len(L):
        l = L[i]; s = l.strip()
        if s.startswith('```'):
            j = i + 1; buf = []
            while j < len(L) and not L[j].strip().startswith('```'): buf.append(L[j]); j += 1
            out.append('<pre><code>' + html.escape("\n".join(buf)) + '</code></pre>'); i = j + 1; continue
        if s in ('', '<br>', '---'): i += 1; continue
        if s.startswith('#'):
            out.append(f'<h3>{inline(s.lstrip("#").strip())}</h3>'); i += 1; continue
        if s.startswith('|'):
            rows = []
            while i < len(L) and L[i].strip().startswith('|'): rows.append(L[i].strip()); i += 1
            cells = [[c.strip() for c in r.strip('|').split('|')] for r in rows if not re.match(r'^\|\s*:?-{3,}', r)]
            h = '<tr>' + ''.join(f'<th>{inline(c)}</th>' for c in cells[0]) + '</tr>'
            b = ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in cells[1:])
            out.append(f'<div class="tb"><table><thead>{h}</thead><tbody>{b}</tbody></table></div>'); continue
        if s.startswith('>'):
            buf = []
            while i < len(L) and L[i].strip().startswith('>'): buf.append(L[i].strip()[1:].strip()); i += 1
            out.append('<blockquote>' + '<br>'.join(inline(x) for x in buf if x) + '</blockquote>'); continue
        if re.match(r'([-*]|\d+\.)\s', s):
            ordered = bool(re.match(r'\d+\.', s)); items = []
            while i < len(L) and (re.match(r'\s*([-*]|\d+\.)\s', L[i]) or (L[i].startswith('  ') and L[i].strip())):
                ind = len(L[i]) - len(L[i].lstrip()); txt = re.sub(r'^([-*]|\d+\.)\s+', '', L[i].strip())
                items.append(f'<li{" class=\"sub\"" if ind >= 2 else ""}>{inline(txt)}</li>'); i += 1
            tag = 'ol' if ordered else 'ul'
            out.append(f'<{tag}>' + ''.join(items) + f'</{tag}>'); continue
        buf = []
        while i < len(L) and L[i].strip() and not re.match(r'\s*([-*]|\d+\.)\s|[#|>]|```', L[i].strip()) and L[i].strip() not in ('<br>', '---'):
            buf.append(L[i].strip()); i += 1
        out.append('<p>' + inline(' '.join(buf)) + '</p>')
    return "\n".join(out)
