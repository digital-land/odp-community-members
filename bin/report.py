import sys
import csv


interventions = {
    "Adopting and designing new services": "software",
    "Adopting new services and integrating with existing software": "integration",
    "Development management software": "integration",
    "Digital service improvements": "improvement",
    "PropTech": "PropTech",
    "Other innovative digital planning projects": "other",
}

organisations = {}
organisation_names = {}
for row in csv.DictReader(open("var/cache/organisation.csv", newline="")):
    organisation_names[row["name"]] = row["organisation"]
    organisations[row["organisation"]] = row

# Fixup Colchester's name ..
organisation_names["Colchester City Council"] = "local-authority:COL"
organisations["local-authority:COL"]["name"] = "Colchester City Council"

# TBD: create and use a recociliation dataset
for o, n in [
    ("The City of London Corporation", "City of London Corporation"),
    ("West Lindsey", "West Lindsey District Council"),
    ("Liverpool Council", "Liverpool City Council"),
    ("The London Borough of Redbridge", "London Borough of Redbridge"),
    ("Wirral Council", "Wirral Borough Council"),
    ("Basingstoke & Deane Borough Council", "Basingstoke and Deane Borough Council"),
    ("Bury Council", "Bury Metropolitan Borough Council"),
    ("Calderdale Council", "Calderdale Metropolitan Borough Council"),
    ("Cotswolds District Council","Cotswold District Council"),
    ("Halton Borough Councils","Halton Borough Council"),
    ("King's Lynn and West Norfolk Borough Council","Borough Council of King's Lynn and West Norfolk"),
    ("Oldham Council","Oldham Metropolitan Borough Council"),
    ("South Staffordshire District Council","South Staffordshire Council"),
    ("Stoke on Trent City Council","Stoke-on-Trent City Council"),
    ("East Herts District Council","East Hertfordshire District Council"),
    ("Central Bedfordshire","Central Bedfordshire Council"),
    ("City of Lincoln", "City of Lincoln Council"),
]:
    organisation_names[o] = organisation_names[n]

ignore = ["Central Lincolnshire", "Greater Cambridge Shared Planning"]

def find_organisation(name):
    name = name.strip()
    if name in organisation_names:
        return organisation_names[name]
    raise NameError(name)


fieldnames = ["organisation", "name", "section"]

seen = {}
incorrect = {}
mismatch = {}
errors = 0
section = ""
intervention = ""
members = {}
defunct = set()

for line in open("community-members.txt"):
    line = line.strip()

    if line.startswith("<h3>"):
        section = line[4:-1]
        intervention = interventions[section]
        continue

    if line in ignore:
        continue

    try:
        organisation = find_organisation(line)
    except NameError as e:
        print(f"Unknown organisation: {e}")
        errors += 1
        continue

    name = organisations[organisation]["name"]
    if line != name:
        mismatch[line] = name

    # fix Buckinghamshire
    if organisations[organisation]["end-date"]:
        defunct.add(organisation)

    seen.setdefault(name, {"names": set(), "lines": []})
    seen[name]["names"].add(line)
    seen[name]["lines"].append((line, section))

    members.setdefault(organisation, set())
    members[organisation].add(intervention)


print("\nThe following organisation has been disolved:")
for organisation in defunct:
    o = organisations[organisation]
    print(f'* "{o["name"]}" ({o["end-date"]})')

print("\nThe following names are listed as community members, but are skipped in this reporting as they aren't planning authorities:")
for name in sorted(ignore):
    print(f"* {name}")

print("\nThe following organisations are listed using different names in different sections on the page:")
for name, item in sorted(seen.items()):
    if len(item["names"]) > 1:
        print(f"* {name} is listed as:")
        for line, section in sorted(item["lines"]):
            print(f"  - {line} ({section})")

print("\nThe following organisations have an incorrect or informal name, making them hard to match:")
for line, name  in sorted(mismatch.items()):
    if line not in incorrect:
        print(f'* "{line}" should be "{name}"')

fieldnames = ["organisation", "interventions"]
w = csv.DictWriter(open("members.csv", "w", newline=""), fieldnames)
w.writeheader()
for organisation, interventions in sorted(members.items()):
    row = {"organisation": organisation, "interventions": ";".join(interventions)}
    w.writerow(row)


# compare with performance data
set_list = ["innovation", "engagement", "improvement", "integration", "software", "Software", "PropTech", "other", "mention"]
community_sets = {}
project_sets = {}
for _set in set_list:
    community_sets[_set] = set()
    project_sets[_set] = set()

for row in csv.DictReader(open("var/specification/project-organisation.csv", newline="")):
    if row["project"] in ["open-digital-planning"]:
        project_sets["mention"].add(row["organisation"])

for row in csv.DictReader(open("var/specification/award.csv", newline="")):
    for organisation in [row["organisation"]] + row["organisations"].split(";"):
        if organisation:
            if row["intervention"] in set_list:
                project_sets["mention"].add(row["organisation"])
                project_sets[row["intervention"]].add(row["organisation"])

for organisation, interventions in members.items():
    for intervention in interventions:
        community_sets["mention"].add(organisation)
        community_sets[intervention].add(organisation)
        if intervention in ["software", "integration", "improvement", "other"]:
            community_sets["Software"].add(organisation)
        if intervention in ["innovation", "engagement"]:
            community_sets["PropTech"].add(organisation)

for side in ["Software", "innovation"]:
    print(f"\nThe following organisations have been funded for {side} but are missing from the page:")
    for organisation in sorted(project_sets[side]):
        if organisation not in community_sets[side]:
            print(f'* {organisations[organisation]["name"]}')

for side in ["Software", "innovation"]:
    print(f"\nThe following organisations are on the page, but haven't been funded for {side}:")
    for organisation in sorted(community_sets[side]):
        if organisation not in project_sets[side]:
            print(f'* {organisations[organisation]["name"]}')

if errors:
    sys.exit(2)
