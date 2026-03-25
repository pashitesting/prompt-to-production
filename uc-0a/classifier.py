import argparse
import csv
import re

def classify_complaint(row: dict) -> dict:
    """
    Classify a single complaint row.
    Returns: dict with keys: complaint_id, category, priority, reason, flag
    """
    desc = row.get('description', '').lower()
    
    # Priority keywords evaluation
    priority = "Standard"
    urgent_keywords = ["injury", "child", "school", "hospital", "ambulance", "fire", "hazard", "fell", "collapse"]
    
    urgent_reason_word = None
    for kw in urgent_keywords:
        if kw in desc:
            priority = "Urgent"
            urgent_reason_word = kw
            break
            
    # Category evaluation
    cat_matches = []
    
    if "pothole" in desc:
        cat_matches.append(("Pothole", "pothole"))
    if "flood" in desc or "water" in desc or "rain" in desc:
        cat_matches.append(("Flooding", "flood/water/rain"))
    if "streetlight" in desc or "light" in desc or "dark" in desc:
        cat_matches.append(("Streetlight", "streetlight/light/dark"))
    if "waste" in desc or "garbage" in desc or "animal" in desc or "dump" in desc:
        cat_matches.append(("Waste", "waste/garbage/animal/dump"))
    if "music" in desc or "noise" in desc:
        cat_matches.append(("Noise", "music/noise"))
    if "road surface" in desc or "crack" in desc or "tiles broken" in desc:
        cat_matches.append(("Road Damage", "road surface/crack/tiles broken"))
    if "heritage" in desc:
        cat_matches.append(("Heritage Damage", "heritage"))
    if "heat" in desc:
        cat_matches.append(("Heat Hazard", "heat"))
    if "drain blocked" in desc or "drain" in desc or "manhole" in desc:
        cat_matches.append(("Drain Blockage", "drain/manhole"))

    # Ensure mutually exclusive matching or ambiguous flagging
    if len(cat_matches) == 1:
        category = cat_matches[0][0]
        cat_reason = f"the term '{cat_matches[0][1]}' was explicitly found"
        flag = ""
    elif len(cat_matches) > 1:
        category = "Other"
        flag = "NEEDS_REVIEW"
        matched_terms = ", ".join([m[1] for m in cat_matches])
        cat_reason = f"multiple conflicting categories matched ({matched_terms}) causing ambiguity"
    else:
        category = "Other"
        flag = "NEEDS_REVIEW"
        cat_reason = "no specific allowed category terms were found"
        
    reason_sentence = f"The category '{category}' was chosen because {cat_reason}."
    if priority == "Urgent":
        reason_sentence += f" The priority is {priority} due to the severity keyword '{urgent_reason_word}' present in the text."
        
    return {
        "complaint_id": row.get("complaint_id", ""),
        "category": category,
        "priority": priority,
        "reason": reason_sentence,
        "flag": flag
    }


def batch_classify(input_path: str, output_path: str):
    """
    Read input CSV, classify each row, write results CSV.
    Must: flag nulls, not crash on bad rows, produce output even if some rows fail.
    """
    results = []
    fieldnames = ["complaint_id", "category", "priority", "reason", "flag"]
    
    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            for row in reader:
                # Handle unexpectedly null or completely empty rows
                if not row or not any(row.values()):
                    continue
                    
                try:
                    classified = classify_complaint(row)
                    results.append(classified)
                except Exception as e:
                    # Do not crash on bad rows
                    results.append({
                        "complaint_id": row.get("complaint_id", "ERROR_NULL"),
                        "category": "Other",
                        "priority": "Standard",
                        "reason": f"Processing crashed: {str(e)}",
                        "flag": "NEEDS_REVIEW"
                    })
    except Exception as e:
        print(f"Fatal error reading {input_path}: {e}")
        return
        
    try:
        with open(output_path, 'w', encoding='utf-8', newline='') as out_f:
            writer = csv.DictWriter(out_f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(results)
    except Exception as e:
        print(f"Fatal error writing to {output_path}: {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UC-0A Complaint Classifier")
    parser.add_argument("--input",  required=True, help="Path to test_[city].csv")
    parser.add_argument("--output", required=True, help="Path to write results CSV")
    args = parser.parse_args()
    
    batch_classify(args.input, args.output)
    print(f"Done. Results written to {args.output}")
