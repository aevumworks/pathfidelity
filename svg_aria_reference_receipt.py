"""Check explicit ordered SVG root text-alternative references, not AX computation."""
import xml.etree.ElementTree as ET

NS="{http://www.w3.org/2000/svg}"


def inventory(raw):
    if type(raw) is not bytes or not 0<len(raw)<=1024*1024:
        raise ValueError("bounded trusted SVG required")
    if b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():
        raise ValueError("unsupported XML")
    root=ET.fromstring(raw)
    if root.tag!=NS+"svg":raise ValueError("SVG root required")
    ids={}
    for e in root.iter():
        ident=e.get("id")
        if ident is not None:
            if not ident or ident in ids:raise ValueError("ambiguous ID")
            ids[ident]=e
    result={"role":root.get("role")}
    for field in ("aria-labelledby","aria-describedby"):
        refs=root.get(field,"").split()
        if len(refs)>128 or len(set(refs))!=len(refs):raise ValueError("unsupported reference roster")
        texts=[]
        for ref in refs:
            if ref not in ids:texts.append(None)
            else:
                node=ids[ref]
                if node.tag not in (NS+"title",NS+"desc") or len(node):
                    raise ValueError("only simple title/desc targets supported")
                texts.append(node.text or "")
        result[field]=texts
    return result


def review(raw,role,labels,descriptions):
    expected={"role":role,"aria-labelledby":labels,"aria-describedby":descriptions}
    actual=inventory(raw)
    return {"matched":actual==expected,"role_matches":actual["role"]==role,
            "labels_match":actual["aria-labelledby"]==labels,
            "descriptions_match":actual["aria-describedby"]==descriptions,
            "unresolved_labels":actual["aria-labelledby"].count(None),
            "unresolved_descriptions":actual["aria-describedby"].count(None)}
