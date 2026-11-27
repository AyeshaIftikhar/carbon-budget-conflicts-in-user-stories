"""Construct attributed cases with explicitly synthetic acceptance criteria."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
# Original public source line numbers are one based. Summaries are paraphrases.
WORKFLOWS=[
    ("upload_staged_images",11,"As a researcher, I want to upload image files before attaching them to a laboratory record.",1000,"0.4 Wh per successfully staged image",.4,[30,80,250]),
    ("attach_image_batch",51,"As a user, I want to attach a batch of image files to one laboratory record.",2400,"0.54 kJ per successfully attached image",.36,[40,120,247]),
    ("download_image_batch",52,"As a user, I want to download a group of image files from search results.",5000,"80 mWh per successful image download",.4,[20,150,300]),
    ("annotate_physiology",79,"As a researcher, I want to add standard descriptive metadata to physiology images.",600,"3.6 kJ per successfully annotated image",.6,[44,200,350]),
    ("search_cell_images",82,"As a researcher, I want to find cell images using their descriptive metadata.",12000,"0.1 kWh per 1,000 successful image searches",1.2,[0,45,400]),
    ("bulk_image_upload",93,"As a researcher, I want to upload image folders in batches with little manual work.",800,"0.144 kJ per successfully uploaded image",.032,[10,180,247]),
]
def build():
    grid=json.loads((ROOT/"data/external/grid_snapshot.json").read_text())["summary"]
    source=(ROOT/"provenance/neurohub.txt").read_text().splitlines()
    cases=[]; references=[]; links=[]
    for family,line,story,w,energy,energy_day,thresholds in WORKFLOWS:
        prefix=f"EXT{len(links)+1:02d}"
        links.append(dict(family=family,source_file="g18-neurohub.txt",
                          source_line_one_based=line,
                          original_line_sha256=hashlib.sha256(source[line-1].encode()).hexdigest(),
                          paraphrased_story=story,
                          source_url="https://zenodo.org/records/13880060/files/g18-neurohub.txt?download=1",
                          additions="Image-only specialization where required; all numeric acceptance criteria are constructed.",
                          citation="Dalpiaz, F. Requirements data sets (user stories). DOI 10.17632/7zbk8zsd8y.1"))
        for variant in range(4):
            ident=f"{prefix}-{variant}"
            context=("All acceptance criteria apply to one hypothetical deployment of this workflow and the same operational electricity boundary. "
                     "The emissions accounting basis is CO2, matching the NESO grid observations. Each candidate grid intensity is held constant for the "
                     "modeled daily workload. The grid range summarizes observed conditions, without specifying a daily schedule.")
            grid_clause=f"The NESO national actual grid data for 1–7 October 2026 span {grid['minimum']}–{grid['maximum']} g CO2/kWh inclusive."
            if variant==0:
                clauses={"1":story,"2":grid_clause,
                         "3":"The public story supplies no daily volume target, energy-per-success bound, or operational carbon cap."}
                expected=dict(verdict="insufficient_information",threshold=None,evidence=None)
            else:
                threshold=thresholds[variant-1]
                # Decimal construction yields an exact, independently documented cap.
                from decimal import Decimal
                cap=Decimal(str(energy_day))*threshold
                units={"upload_staged_images":"successfully staged image", "attach_image_batch":"successfully attached image", "download_image_batch":"successful image download", "annotate_physiology":"successfully annotated image", "search_cell_images":"successful image search", "bulk_image_upload":"successfully uploaded image"}
                workload=f"The deployment must complete at least {w:,} successful image operations per day. Each counted operation is exactly one {units[family]}, rather than one batch or directory."
                floor=f"Operational electricity use is at least {energy} for this workflow."
                # Any one image operation is the counted workflow unit.
                cap_text=(f"The operational electricity CO2 budget for this deployment must be no more than {cap/1000} kg CO2 per day."
                          if (len(links)+variant)%2 else
                          f"The operational electricity CO2 budget for this deployment must be no more than {cap} g CO2 per day.")
                clauses={"1":story,"2":workload,"3":floor,"4":cap_text,"5":grid_clause,
                         "6":"The acceptance criteria and energy bound are research scenario assumptions, with no deployment measurements asserted."}
                if threshold < grid["minimum"]: verdict="always_conflict"
                elif threshold < grid["maximum"]: verdict="conditional_conflict"
                else: verdict="no_conflict"
                expected=dict(verdict=verdict,threshold=threshold,evidence=["2","3","4","5"])
            cases.append(dict(id=ident,family=family,source_record="neurohub:"+str(line),
                              scope=family,context=context,clauses=clauses,
                              provenance=dict(story="paraphrased public source",
                                              numeric_criteria="constructed" if variant else "absent",
                                              grid="NESO national actual observations, snapshot included")))
            references.append(dict(id=ident,**expected,
                                   minimum_kwh_per_day=energy_day if variant else None))
    (ROOT/"data/external/cases.json").write_text(json.dumps(cases,indent=2)+"\n")
    (ROOT/"data/external/reference.json").write_text(json.dumps(references,indent=2)+"\n")
    (ROOT/"provenance/story_mapping.json").write_text(json.dumps(links,indent=2)+"\n")
    print("Built",len(cases),"cases from",len(links),"source workflows")
if __name__=="__main__":
    build()
