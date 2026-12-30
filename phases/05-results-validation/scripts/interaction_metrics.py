"""Compare explicitly defined residue/type interaction fingerprints."""

def compare(reference, docked):
    r, d = set(reference), set(docked)
    overlap = r & d
    union = r | d
    recall = len(overlap)/len(r) if r else None
    precision = len(overlap)/len(d) if d else None
    jaccard = len(overlap)/len(union) if union else None
    f1 = 2*len(overlap)/(len(r)+len(d)) if r or d else None
    return dict(reference=len(r),docked=len(d),recovered=len(overlap),lost=len(r-d),gained=len(d-r),recall=recall,precision=precision,jaccard=jaccard,f1=f1)


if __name__=="__main__":
    import json
    example=compare({("A","10","hbond"),("A","20","hydrophobic")},{("A","10","hbond"),("A","30","hydrophobic")})
    print(json.dumps(example,indent=2))
