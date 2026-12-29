#!/usr/bin/env python3
"""Read-only static inventory of tracked GCO assets. Reports candidates, not legal clearance."""
import argparse, collections, hashlib, json, pathlib, posixpath, re, subprocess
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

ROOT = "carbon-observatory/"
OWN_HOST = "ronakgadhvi.github.io"
SITE_PREFIX = "/Dr.ronakgadhvi.github.io/"
TEXT = {".html",".htm",".js",".mjs",".cjs",".css",".json",".geojson",".csv",".tsv",".md",".txt",".svg",".xml",".yml",".yaml",".py"}
URL_RE = re.compile(r"https?://[^\s<>\"'\x60)\\]+", re.I)
SIGNALS = {
    "browser-storage": re.compile(r"\b(?:localStorage|sessionStorage|indexedDB|document\.cookie)\b"),
    "network-code": re.compile(r"\b(?:fetch\s*\(|XMLHttpRequest|sendBeacon\s*\(|WebSocket\s*\(|EventSource\s*\()"),
    "form-submission-code": re.compile(r"\b(?:\.submit\s*\(|\.requestSubmit\s*\(|FormData\s*\(|method\s*:\s*['\"]POST['\"])",re.I),
    "analytics-candidate": re.compile(r"google-analytics\.com|googletagmanager\.com|\bgtag\s*\(|analytics\.track\(|plausible\.io|hotjar\.com|posthog\.com|clarity\.ms",re.I),
    "employer-domain": re.compile(r"[\w.+-]+@teri\.res\.in\b",re.I),
    "email-literal": re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",re.I),
    "external-embed-code": re.compile(r"\bcreateElement\s*\(\s*['\"]iframe['\"]|<iframe\b",re.I),
}
CANDIDATE_FORM_TYPES={"email","tel","file","password","hidden"}
RESOURCE_ATTRS={"script":{"src"},"link":{"href"},"img":{"src","srcset"},"source":{"src","srcset"},"iframe":{"src"},"embed":{"src"},"object":{"data"},"audio":{"src"},"video":{"src","poster"},"track":{"src"},"input":{"src"}}
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs=[];self.flags=collections.Counter();self.lang="";self.gu=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="html": self.lang=a.get("lang","") or ""
        if a.get("lang")=="gu" or "data-gu" in a: self.gu=True
        if tag=="form": 
            self.flags["form"]+=1
            if a.get("action"): self.flags["form-action"]+=1
        if tag=="input" and (a.get("type") or "text").lower() in CANDIDATE_FORM_TYPES:self.flags["sensitive-input-candidate"]+=1
        if tag=="iframe":self.flags["iframe"]+=1
        if tag=="base":self.flags["base-url"]+=1
        if tag in ("a","area") and a.get("href"):self.refs.append((a["href"],"navigation"))
        if tag=="form" and a.get("action"):self.refs.append((a["action"],"form-action"))
        for key in RESOURCE_ATTRS.get(tag,set()):
            if a.get(key):
                if key=="srcset":
                    if not a[key].startswith("data:"):
                        for item in a[key].split(","):
                            parts=item.strip().split()
                            if parts:self.refs.append((parts[0],"resource"))
                elif tag=="link" and (a.get("rel") or "").lower() in {"canonical","alternate","author","help","license"}:self.refs.append((a[key],"metadata"))
                else:self.refs.append((a[key],"resource"))
        if tag=="meta" and (a.get("http-equiv") or "").lower()=="refresh":
            match=re.search(r"url\s*=\s*(.+)$",a.get("content","") or "",re.I)
            if match:self.refs.append((match.group(1).strip(" '\""),"redirect"))
    def handle_data(self,data):
        if re.search(r"[\u0A80-\u0AFF]",data):self.gu=True
    def handle_startendtag(self,tag,attrs):self.handle_starttag(tag,attrs)
def git(root,*args):
    return subprocess.check_output(["git","-C",str(root),*args])
def local_target(page,url):
    # Only resolve the repository project-site base; unknown absolute roots are flagged.
    try: u=urlsplit(url.strip())
    except ValueError:return "unresolved",None
    if u.scheme in ("mailto","tel"):return u.scheme,None
    if u.scheme in ("javascript","data","blob","about"):return "special",None
    if u.scheme not in ("","http","https"):return "special",None
    if u.netloc:
        if u.hostname!=OWN_HOST:return "external",None
        if not u.path.startswith(SITE_PREFIX):return "external",None
        path=unquote(u.path[len(SITE_PREFIX):])
    elif u.path.startswith(SITE_PREFIX):path=unquote(u.path[len(SITE_PREFIX):])
    elif u.path.startswith("/"):return "root-relative",None
    elif not u.path:return "fragment-or-query",None
    else:path=posixpath.join(posixpath.dirname(page),unquote(u.path))
    path=posixpath.normpath(path)
    if path.startswith("../") or path=="..":return "outside",None
    return "local",path
def external_host(url):
    try:
        u=urlsplit(url if not url.startswith("//") else "https:"+url)
        return (u.hostname or "").lower()
    except ValueError:return ""
def provider(host):
    return host=="verra.org" or host.endswith(".verra.org")
def scan(root,tracked,history):
    gco=sorted(p for p in tracked if p.startswith(ROOT) and (root/p).is_file())
    assets=[]; refs=collections.defaultdict(set); missing=set(); contact=collections.defaultdict(set); flags=collections.defaultdict(set); pages=[]; gu_pages=[]; deep=set(); deep_literals=set(); unreadable=[]
    for path in gco:
        loc=root/path; suffix=loc.suffix.lower(); data=loc.read_bytes(); assets.append({"file":path,"extension":suffix or "(none)","bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()})
        if suffix not in TEXT:continue
        try: body=data.decode("utf-8")
        except UnicodeDecodeError:unreadable.append(path);continue
        # No personal information, URL queries, or source content is copied to the report.
        for m in URL_RE.finditer(body):
            host=external_host(m.group())
            if host:refs[(host,"text-url")].add(path)
            if provider(host):
                try:
                    if urlsplit(m.group()).path not in ("","/"):deep_literals.add(path)
                except ValueError:pass
        # Code signals and contacts are candidates; data files are not searched for contact literals.
        if suffix in {".html",".htm",".js",".mjs",".cjs",".css"}:
            for label,pat in SIGNALS.items():
                if pat.search(body):flags[label].add(path)
        if suffix not in {".html",".htm"}:continue
        pages.append(path);parser=Page();parser.feed(body);parser.close()
        if parser.gu:gu_pages.append(path)
        for name,count in parser.flags.items():
            if count:flags[name].add(path)
        for raw,kind in parser.refs:
            status,target=local_target(path,raw)
            if status=="local":
                if target not in tracked and posixpath.normpath(posixpath.join(target,"index.html")) not in tracked:missing.add((path,kind,target))
            elif status=="external":
                host=external_host(raw)
                if host:
                    refs[(host,kind)].add(path)
                    if kind=="navigation" and provider(host):
                        try:
                            if urlsplit(raw).path not in ("","/"):deep.add(path)
                        except ValueError:pass
            elif status in ("mailto","tel"): contact[status].add(path)
            elif status in ("root-relative","outside","unresolved"):flags[status+"-reference"].add(path)
    removed=sorted(set(history)-set(gco))
    return {"status":"HOLD — source rights, privacy and human review not cleared","scope":"Tracked current carbon-observatory/ files; static references only. Ancestor-history path names inventoried, not historical content. Personal site not audited beyond GCO handoff. No external URL fetched.",
        "counts":{"assets":len(assets),"bytes":sum(x["bytes"] for x in assets),"html_pages":len(pages),"pages_with_gujarati_signal":len(gu_pages),"pages_without_gujarati_signal":len(pages)-len(gu_pages),"missing_static_references":len(missing),"external_hosts":len({k[0] for k in refs}),"external_resource_hosts":len({k[0] for k in refs if k[1]=="resource"}),"historical_only_paths":len(removed)},
        "asset_types":dict(sorted(collections.Counter(a["extension"] for a in assets).items())),"assets":assets,"pages":pages,"pages_without_gujarati_signal":sorted(set(pages)-set(gu_pages)),
        "missing_static_references":[{"page":p,"kind":k,"target":v} for p,k,v in sorted(missing)],
        "external_references":[{"host":host,"kind":kind,"files":sorted(files)} for (host,kind),files in sorted(refs.items())],
        "static_signals":{k:sorted(v) for k,v in sorted(flags.items())},"contact_link_candidates":{k:sorted(v) for k,v in sorted(contact.items())},"verra_deep_link_candidates":sorted(deep),"verra_deep_link_literals":sorted(deep_literals),"historical_only_paths":removed,"unreadable_text_files":unreadable}
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--root",default=".");ap.add_argument("--out",default="/tmp/gco-release-inventory.json");args=ap.parse_args();root=pathlib.Path(args.root).resolve()
    tracked={p for p in git(root,"ls-files","-z").decode("utf-8","replace").split("\0") if p}
    history={p for p in git(root,"log","HEAD","--format=","--name-only","--",ROOT).decode("utf-8","replace").splitlines() if p.startswith(ROOT)}
    report=scan(root,tracked,history);report["commit"]=git(root,"rev-parse","HEAD").decode().strip()
    dest=pathlib.Path(args.out);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    # Console summary intentionally contains only filenames/counts, no contact details or URLs.
    print("GCO_STATIC_COUNTS "+json.dumps(report["counts"],ensure_ascii=False))
    print("GCO_ASSET_TYPES "+json.dumps(report["asset_types"]))
    for k,v in report["static_signals"].items():print("GCO_SIGNAL "+k+" "+str(len(v))+" "+json.dumps(v[:35]))
    print("GCO_CONTACT_CANDIDATES "+json.dumps(report["contact_link_candidates"]))
    print("GCO_VERRA_DEEP_LINK_CANDIDATES "+json.dumps(report["verra_deep_link_candidates"]))
    print("GCO_VERRA_DEEP_LINK_LITERALS "+json.dumps(report["verra_deep_link_literals"]))
    print("GCO_MISSING_STATIC "+json.dumps(report["missing_static_references"][:100],ensure_ascii=False))
    print("GCO_EXTERNAL_RESOURCE_HOSTS "+json.dumps([x for x in report["external_references"] if x["kind"]=="resource"]))
    print("GCO_PAGES_WITHOUT_GUJARATI_SIGNAL "+json.dumps(report["pages_without_gujarati_signal"]))
    print("GCO_RELEASE_DECISION HOLD — audit execution does not authorize public release")
if __name__=="__main__":main()
