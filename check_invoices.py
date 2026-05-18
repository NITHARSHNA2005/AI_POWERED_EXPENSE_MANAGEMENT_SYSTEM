import json

with open("all_results.json") as f:
    data = json.load(f)

results = data.get("results", [])

stats = {
    "total": len(results),
    "with_gst": 0,
    "without_gst": 0,
    "has_cgst_sgst": 0,
    "has_igst": 0,
    "missing_pan": 0,
    "missing_gstin": 0,
    "vendors": set(),
    "has_line_items": 0
}

for r in results:
    if r.get("status") == "success":
        d = r.get("data", {})
        v = r.get("validations", {})
        
        if d.get("is_gst_invoice"):
            stats["with_gst"] += 1
        else:
            stats["without_gst"] += 1
            
        if d.get("total_cgst") or d.get("total_sgst"):
            stats["has_cgst_sgst"] += 1
            
        if d.get("total_igst"):
            stats["has_igst"] += 1
            
        if v.get("missing_vendor_pan"):
            stats["missing_pan"] += 1
            
        if v.get("missing_vendor_gstin"):
            stats["missing_gstin"] += 1
            
        if d.get("vendor_name"):
            stats["vendors"].add(d.get("vendor_name"))
            
        if d.get("line_items"):
            stats["has_line_items"] += 1

stats["unique_vendors"] = len(stats["vendors"])
stats.pop("vendors")

print(json.dumps(stats, indent=2))
